# -*- coding: utf-8 -*-
"""گام ۹۸۲ — سازگاری AVEVA PI Server Access
(لاین ۱): نقص‌های D1 تا D8 گام ۹۷۹ (fuzz979-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz979؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۷۹ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۷۹ ماند (دو بُعد
تحلیلی).
شش نام مستند غایب ماندهٔ گام ۹۷۹ گرفته شد
(findElementByName و findElementByPath و
findElementByTemplate و findAttributeByPath و
getRootElements و listSupportedUnits؛ غیبت هر شش نام
پیش از ساخت در برابر mr.BUILTINS با جمع کل ۷۱۲۴
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۶ است). خانواده نام سادهٔ
مستند غایب دیگری ندارد: بازشماری گام ۹۷۹ نوزده نام
یکتا داد (هشت نام ساختهٔ آن گام و شش نام ماندهٔ این
گام و پنج نام از پیش حاضر getChildren و getParent و
read و write و readHistory)؛ پس نام تازهٔ هفتم و
هشتمی ساخته نشد و پنج نام حاضر نیز بازسازی نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(نشانی در notes/compat/compat982-fa.md):
afclient کلاینت PI Asset Framework می‌سازد؛
listDatabases پایگاه‌های دادهٔ موجود در سرور AF
متصل را فهرست می‌کند؛ selectDatabase کلاینت AF را
به پایگاه دادهٔ مشخص وصل می‌کند؛ getElement عنصر
والد ویژگی AF را برمی‌گرداند؛ getAttributes
ویژگی‌های عنصر AF را با نام می‌گیرد؛ piclient
کلاینت PI Data Archive می‌سازد؛ tags برچسب‌های PI
Data Archive را فهرست می‌کند؛ viewer دادهٔ PI
Data Archive را تصویر می‌کند؛ findElementByName
عنصرهای AF را با نام می‌جوید؛ findElementByPath
عنصر AF را با مسیر می‌جوید؛ findElementByTemplate
عنصرهای AF را با قالب می‌جوید؛ findAttributeByPath
ویژگی AF را با مسیر می‌جوید؛ getRootElements
عنصرهای ریشهٔ پایگاه دادهٔ AF را برمی‌گرداند؛
listSupportedUnits واحدهای پشتیبانی‌شده را فهرست
می‌کند. بیش از این ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۷۹.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ اتصالی به سرور AVEVA PI ساخته نمی‌شود،
هیچ کلاینت AF و PI Data Archive مستندی ساخته
نمی‌شود، هیچ پایگاه داده و عنصر و ویژگی و برچسب و
واحدی خوانده یا جست‌وجو نمی‌شود و هیچ تصویری گشوده
نمی‌شود و HasAvevaPIAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۷۹ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه کلاینت PI Asset Framework مستند و Connected صفر
ماند و سنجاق ماند.
D2 نیمه‌بسته: listDatabases میدان
HasListedDatabases صفرِ صادقانه و شمار واقعیِ ورودی
NumListDatabasesSets و نشاندن سازگاری را دارد؛ هیچ
پایگاه دادهٔ AF خوانده نمی‌شود و Connected صفر ماند
و سنجاق ماند.
D3 نیمه‌بسته: selectDatabase میدان
HasSelectedDatabase صفرِ صادقانه و شمار واقعیِ ورودی
NumSelectDatabaseSets و نشاندن سازگاری را دارد؛ هیچ
اتصالی به پایگاه دادهٔ AF ساخته نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: getElement میدان
HasRetrievedElement صفرِ صادقانه و شمار واقعیِ ورودی
NumGetElementSets و نشاندن سازگاری را دارد؛ هیچ عنصر
والد ویژگی AF خوانده نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D5 نیمه‌بسته: getAttributes میدان
HasRetrievedAttributes صفرِ صادقانه و شمار واقعیِ
ورودی NumGetAttributesSets و نشاندن سازگاری را دارد؛
هیچ ویژگی عنصر AF خوانده نمی‌شود و Launched صفر ماند
و سنجاق ماند.
D6 نیمه‌بسته: piclient میدان HasCreatedPiClient
صفرِ صادقانه و شمار واقعیِ ورودی NumPiclientSets و
نشاندن سازگاری را دارد؛ هیچ کلاینت PI Data Archive
ساخته نمی‌شود و آرگومان مستند شیء کلاینت PI گرفته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: tags میدان HasListedTags صفرِ
صادقانه و شمار واقعیِ ورودی NumTagsSets و نشاندن
سازگاری را دارد؛ هیچ برچسب PI Data Archive خوانده
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: viewer میدان HasOpenedViewer صفرِ
صادقانه و شمار واقعیِ ورودی NumViewerSets و نشاندن
سازگاری را دارد و شش نام مستند تازهٔ خانواده ساخته
شد و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ نام سادهٔ مستند
غایب دیگری در خانواده نماند و پنج نام از پیش حاضر
بازسازی نشدند و هیچ سرور AVEVA PI واقعی در کار
نیست و Launched و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر شش نام فقط نام هدف و شمار رکورد
می‌گیرند؛ هیچ جست‌وجوی عنصر و ویژگی و خواندن عنصر
ریشه و فهرست واحدی انجام نمی‌شود)، تفسیر Dim1 در هر
هشت override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatStreaming و NumCompatSettings و
TotalNumModels و NumNameValuePairs و HasAvevaPIAccess
و HasCreatedAfClient و NumAfclientSets و
HasListedDatabases و NumListDatabasesSets و
HasSelectedDatabase و NumSelectDatabaseSets و
HasRetrievedElement و NumGetElementSets و
HasRetrievedAttributes و NumGetAttributesSets و
HasCreatedPiClient و NumPiclientSets و HasListedTags
و NumTagsSets و HasOpenedViewer و NumViewerSets و
TargetNameLength و NumFindElementByNameSets و
HasFoundElementByName و FindElementByNameSetsSet و
NumFindElementByPathSets و HasFoundElementByPath و
FindElementByPathSetsSet و
NumFindElementByTemplateSets و
HasFoundElementByTemplate و
FindElementByTemplateSetsSet و
NumFindAttributeByPathSets و
HasFoundAttributeByPath و FindAttributeByPathSetsSet
و NumGetRootElementsSets و HasRetrievedRootElements و
GetRootElementsSetsSet و NumListSupportedUnitsSets و
HasListedSupportedUnits و ListSupportedUnitsSetsSet و
TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "AvevaPI"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no AVEVA PI server engine is "
                 "available; no AVEVA PI server was "
                 "connected, no PI Asset Framework "
                 "or PI Data Archive client was "
                 "created, no database, element, "
                 "attribute, tag or unit was read "
                 "or searched and no viewer was "
                 "opened")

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
        "afclient": "afclient",
        "listDatabases": "listDatabases",
        "selectDatabase": "selectDatabase",
        "getElement": "getElement",
        "getAttributes": "getAttributes",
        "piclient": "piclient",
        "tags": "tags",
        "viewer": "viewer",
    }
    MODE = {
        "afclient": "Afclient",
        "listDatabases": "ListDatabases",
        "selectDatabase": "SelectDatabase",
        "getElement": "GetElement",
        "getAttributes": "GetAttributes",
        "piclient": "Piclient",
        "tags": "Tags",
        "viewer": "Viewer",
    }
    ENGINE = {nm: "AvevaPI" for nm in KIND}
    SPECIFIC = {
        "afclient": (
            "HasCreatedAfClient",
            "NumAfclientSets"),
        "listDatabases": (
            "HasListedDatabases",
            "NumListDatabasesSets"),
        "selectDatabase": (
            "HasSelectedDatabase",
            "NumSelectDatabaseSets"),
        "getElement": (
            "HasRetrievedElement",
            "NumGetElementSets"),
        "getAttributes": (
            "HasRetrievedAttributes",
            "NumGetAttributesSets"),
        "piclient": (
            "HasCreatedPiClient",
            "NumPiclientSets"),
        "tags": (
            "HasListedTags",
            "NumTagsSets"),
        "viewer": (
            "HasOpenedViewer",
            "NumViewerSets"),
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
                "HasCompatStreaming": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasAvevaPIAccess": sc(0),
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
            "Engine": "AvevaPI",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatStreaming": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasAvevaPIAccess": sc(0),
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

    findElementByName = _prop(
        "findElementByName", 9,
        "NumFindElementByNameSets",
        "HasFoundElementByName",
        "FindElementByNameSetsSet")
    findElementByPath = _prop(
        "findElementByPath", 10,
        "NumFindElementByPathSets",
        "HasFoundElementByPath",
        "FindElementByPathSetsSet")
    findElementByTemplate = _prop(
        "findElementByTemplate", 11,
        "NumFindElementByTemplateSets",
        "HasFoundElementByTemplate",
        "FindElementByTemplateSetsSet")
    findAttributeByPath = _prop(
        "findAttributeByPath", 12,
        "NumFindAttributeByPathSets",
        "HasFoundAttributeByPath",
        "FindAttributeByPathSetsSet")
    getRootElements = _prop(
        "getRootElements", 13,
        "NumGetRootElementsSets",
        "HasRetrievedRootElements",
        "GetRootElementsSetsSet")
    listSupportedUnits = _prop(
        "listSupportedUnits", 14,
        "NumListSupportedUnitsSets",
        "HasListedSupportedUnits",
        "ListSupportedUnitsSetsSet")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "findElementByName": (
            findElementByName,
            "findElementByName\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ عنصری با نام جست‌وجو نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=findElementByName('tgt982a',2);"
            " s=h.NumFindElementByNameSets;", (2, 1)),
        "findElementByPath": (
            findElementByPath,
            "findElementByPath\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ عنصری با مسیر جست‌وجو نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=findElementByPath('tgt982bb',2);"
            " s=h.NumFindElementByPathSets;", (2, 1)),
        "findElementByTemplate": (
            findElementByTemplate,
            "findElementByTemplate\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ عنصری با قالب جست‌وجو نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=findElementByTemplate('tgt982ccc',2);"
            " s=h.NumFindElementByTemplateSets;", (2, 1)),
        "findAttributeByPath": (
            findAttributeByPath,
            "findAttributeByPath\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ ویژگی‌ای با مسیر جست‌وجو نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=findAttributeByPath('tgt982dddd',2);"
            " s=h.NumFindAttributeByPathSets;", (2, 1)),
        "getRootElements": (
            getRootElements,
            "getRootElements\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ عنصر ریشه‌ای خوانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=getRootElements('tgt982eeeee',2);"
            " s=h.NumGetRootElementsSets;", (2, 1)),
        "listSupportedUnits": (
            listSupportedUnits,
            "listSupportedUnits\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ واحدی فهرست نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=listSupportedUnits('tgt982ffffff',2);"
            " s=h.NumListSupportedUnitsSets;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
