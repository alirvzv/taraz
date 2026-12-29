# -*- coding: utf-8 -*-
"""گام ۹۷۸ — سازگاری MATLAB Interface to Neo4j
(لاین ۱): نقص‌های D1 تا D8 گام ۹۷۵ (fuzz975-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz975؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۷۵ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۷۵ ماند (دو بُعد
تحلیلی).
هشت نام مستند غایب ماندهٔ گام ۹۷۵ گرفته شد
(searchRelationByID و searchGraph و addNodeLabel و
removeNodeLabel و removeNodeProperty و
removeRelationProperty و setNodeProperty و
setRelationProperty؛ غیبت هر هشت نام پیش از ساخت در
برابر mr.BUILTINS با جمع کل ۷۱۰۸ راستی‌آزمایی شد و
جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است). یازده نام سادهٔ مستند غایب دیگر همان
خانواده (updateNode و updateRelation و createNode و
createRelation و deleteNode و deleteRelation و
storeDigraph و neo4jStruct2Digraph و executeCypher و
nodeDegree و nodeRelationTypes) صادقانه غایب ماندند
و ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(نشانی در notes/compat/compat978-fa.md):
Neo4jConnect شیء اتصال پایگاه دادهٔ Neo4j است؛ neo4j
اتصال پایگاه دادهٔ Neo4j می‌سازد؛ nodeLabels همهٔ
برچسب‌های گره در پایگاه Neo4j را برمی‌گرداند؛
relationTypes همهٔ نوع‌های رابطه در پایگاه Neo4j را
برمی‌گرداند؛ propertyKeys همهٔ کلیدهای ویژگی در
پایگاه Neo4j را برمی‌گرداند؛ searchNodeByID گره‌های
پایگاه Neo4j را با شناسهٔ گره می‌جوید؛ searchNode
گره‌های پایگاه Neo4j را با برچسب یا کلید و مقدار
ویژگی می‌جوید؛ searchRelation رابطه‌های یک گرهٔ
پایگاه Neo4j را می‌جوید؛ searchRelationByID رابطهٔ
Neo4j را با شناسهٔ رابطه می‌جوید؛ searchGraph
زیرگراف یا همهٔ گراف پایگاه Neo4j را می‌جوید؛
addNodeLabel برچسب‌هایی به گره‌های پایگاه Neo4j
می‌افزاید؛ removeNodeLabel برچسب‌هایی را از گره‌های
پایگاه Neo4j برمی‌دارد؛ removeNodeProperty
ویژگی‌هایی را از گره‌های پایگاه Neo4j برمی‌دارد؛
removeRelationProperty ویژگی‌هایی را از رابطه‌های
پایگاه Neo4j برمی‌دارد؛ setNodeProperty ویژگی‌هایی
برای گره‌های پایگاه Neo4j می‌نشاند؛
setRelationProperty ویژگی‌هایی برای رابطه‌های پایگاه
Neo4j می‌نشاند. بیش از این ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۷۵.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ اتصالی به پایگاه Neo4j ساخته نمی‌شود،
هیچ شیء اتصال Neo4jConnect مستندی ساخته نمی‌شود،
هیچ برچسب گره و نوع رابطه و کلید ویژگی‌ای خوانده
نمی‌شود، هیچ گره و رابطه و زیرگرافی جست‌وجو نمی‌شود
و هیچ برچسب و ویژگی‌ای افزوده یا برداشته یا نشانده
نمی‌شود و HasNeo4jAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۷۵ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء اتصال Neo4jConnect مستند و Connected صفر
ماند و سنجاق ماند.
D2 نیمه‌بسته: neo4j میدان
HasConnectedNeo4jDatabase صفرِ صادقانه و شمار واقعیِ
ورودی NumNeo4jSets و نشاندن سازگاری را دارد؛ هیچ
اتصالی به پایگاه Neo4j ساخته نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: nodeLabels میدان HasReadNodeLabels
صفرِ صادقانه و شمار واقعیِ ورودی NumNodeLabelsSets
و نشاندن سازگاری را دارد؛ هیچ برچسب گره‌ای خوانده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: relationTypes میدان
HasReadRelationTypes صفرِ صادقانه و شمار واقعیِ
ورودی NumRelationTypesSets و نشاندن سازگاری را
دارد؛ هیچ نوع رابطه‌ای خوانده نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: propertyKeys میدان
HasReadPropertyKeys صفرِ صادقانه و شمار واقعیِ
ورودی NumPropertyKeysSets و نشاندن سازگاری را
دارد؛ هیچ کلید ویژگی‌ای خوانده نمی‌شود و Launched
صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: searchNodeByID میدان
HasSearchedNodeByID صفرِ صادقانه و شمار واقعیِ
ورودی NumSearchNodeByIDSets و نشاندن سازگاری را
دارد؛ هیچ جست‌وجوی گره‌ای با شناسه انجام نمی‌شود و
آرگومان مستند شیء اتصال Neo4j گرفته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: searchNode میدان HasSearchedNode
صفرِ صادقانه و شمار واقعیِ ورودی NumSearchNodeSets
و نشاندن سازگاری را دارد؛ هیچ جست‌وجوی گره‌ای انجام
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: searchRelation میدان
HasSearchedRelation صفرِ صادقانه و شمار واقعیِ
ورودی NumSearchRelationSets و نشاندن سازگاری را
دارد و هشت نام مستند تازهٔ خانواده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و روی داده حساب می‌شوند؛ یازده نام سادهٔ مستند غایب
دیگر صادقانه غایب ماندند و هیچ پایگاه Neo4j واقعی
در کار نیست و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ هیچ جست‌وجو و افزودن و برداشتن و نشاندن
برچسب و ویژگی‌ای انجام نمی‌شود)، تفسیر Dim1 در هر
هشت override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatStreaming و NumCompatSettings و
TotalNumModels و NumNameValuePairs و HasNeo4jAccess
و HasCreatedNeo4jConnectObject و
NumNeo4jConnectSets و HasConnectedNeo4jDatabase و
NumNeo4jSets و HasReadNodeLabels و
NumNodeLabelsSets و HasReadRelationTypes و
NumRelationTypesSets و HasReadPropertyKeys و
NumPropertyKeysSets و HasSearchedNodeByID و
NumSearchNodeByIDSets و HasSearchedNode و
NumSearchNodeSets و HasSearchedRelation و
NumSearchRelationSets و TargetNameLength و
NumSearchRelationByIDSets و HasSearchedRelationByID
و SearchRelationByIDSetsSet و NumSearchGraphSets و
HasSearchedGraph و SearchGraphSetsSet و
NumAddNodeLabelSets و HasAddedNodeLabel و
AddNodeLabelSetsSet و NumRemoveNodeLabelSets و
HasRemovedNodeLabel و RemoveNodeLabelSetsSet و
NumRemoveNodePropertySets و HasRemovedNodeProperty
و RemoveNodePropertySetsSet و
NumRemoveRelationPropertySets و
HasRemovedRelationProperty و
RemoveRelationPropertySetsSet و
NumSetNodePropertySets و HasSetNodeProperty و
SetNodePropertySetsSet و NumSetRelationPropertySets
و HasSetRelationProperty و
SetRelationPropertySetsSet و TotalParams نام‌های
تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Neo4j"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Neo4j database engine is "
                 "available; no Neo4j database was "
                 "connected, no Neo4jConnect object "
                 "was created, no node label, "
                 "relationship type or property key "
                 "was read, no node, relationship or "
                 "subgraph was searched and no label "
                 "or property was added, removed or "
                 "set")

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
        "Neo4jConnect": "Neo4jConnect",
        "neo4j": "neo4j",
        "nodeLabels": "nodeLabels",
        "relationTypes": "relationTypes",
        "propertyKeys": "propertyKeys",
        "searchNodeByID": "searchNodeByID",
        "searchNode": "searchNode",
        "searchRelation": "searchRelation",
    }
    MODE = {
        "Neo4jConnect": "Neo4jConnect",
        "neo4j": "Neo4j",
        "nodeLabels": "NodeLabels",
        "relationTypes": "RelationTypes",
        "propertyKeys": "PropertyKeys",
        "searchNodeByID": "SearchNodeByID",
        "searchNode": "SearchNode",
        "searchRelation": "SearchRelation",
    }
    ENGINE = {nm: "Neo4j" for nm in KIND}
    SPECIFIC = {
        "Neo4jConnect": (
            "HasCreatedNeo4jConnectObject",
            "NumNeo4jConnectSets"),
        "neo4j": (
            "HasConnectedNeo4jDatabase",
            "NumNeo4jSets"),
        "nodeLabels": (
            "HasReadNodeLabels",
            "NumNodeLabelsSets"),
        "relationTypes": (
            "HasReadRelationTypes",
            "NumRelationTypesSets"),
        "propertyKeys": (
            "HasReadPropertyKeys",
            "NumPropertyKeysSets"),
        "searchNodeByID": (
            "HasSearchedNodeByID",
            "NumSearchNodeByIDSets"),
        "searchNode": (
            "HasSearchedNode",
            "NumSearchNodeSets"),
        "searchRelation": (
            "HasSearchedRelation",
            "NumSearchRelationSets"),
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
                "HasNeo4jAccess": sc(0),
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
            "Engine": "Neo4j",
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
            "HasNeo4jAccess": sc(0),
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

    searchRelationByID = _prop(
        "searchRelationByID", 9,
        "NumSearchRelationByIDSets",
        "HasSearchedRelationByID",
        "SearchRelationByIDSetsSet")
    searchGraph = _prop(
        "searchGraph", 10,
        "NumSearchGraphSets",
        "HasSearchedGraph",
        "SearchGraphSetsSet")
    addNodeLabel = _prop(
        "addNodeLabel", 11,
        "NumAddNodeLabelSets",
        "HasAddedNodeLabel",
        "AddNodeLabelSetsSet")
    removeNodeLabel = _prop(
        "removeNodeLabel", 12,
        "NumRemoveNodeLabelSets",
        "HasRemovedNodeLabel",
        "RemoveNodeLabelSetsSet")
    removeNodeProperty = _prop(
        "removeNodeProperty", 13,
        "NumRemoveNodePropertySets",
        "HasRemovedNodeProperty",
        "RemoveNodePropertySetsSet")
    removeRelationProperty = _prop(
        "removeRelationProperty", 14,
        "NumRemoveRelationPropertySets",
        "HasRemovedRelationProperty",
        "RemoveRelationPropertySetsSet")
    setNodeProperty = _prop(
        "setNodeProperty", 15,
        "NumSetNodePropertySets",
        "HasSetNodeProperty",
        "SetNodePropertySetsSet")
    setRelationProperty = _prop(
        "setRelationProperty", 16,
        "NumSetRelationPropertySets",
        "HasSetRelationProperty",
        "SetRelationPropertySetsSet")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "searchRelationByID": (
            searchRelationByID,
            "searchRelationByID\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ رابطه‌ای با شناسه جست‌وجو نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=searchRelationByID('tgt978a',2);"
            " s=h.NumSearchRelationByIDSets;", (2, 1)),
        "searchGraph": (
            searchGraph,
            "searchGraph\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ زیرگرافی جست‌وجو نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=searchGraph('tgt978bb',2);"
            " s=h.NumSearchGraphSets;", (2, 1)),
        "addNodeLabel": (
            addNodeLabel,
            "addNodeLabel\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ برچسبی به گره افزوده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=addNodeLabel('tgt978ccc',2);"
            " s=h.NumAddNodeLabelSets;", (2, 1)),
        "removeNodeLabel": (
            removeNodeLabel,
            "removeNodeLabel\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ برچسبی از گره برداشته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=removeNodeLabel('tgt978dddd',2);"
            " s=h.NumRemoveNodeLabelSets;", (2, 1)),
        "removeNodeProperty": (
            removeNodeProperty,
            "removeNodeProperty\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ ویژگی‌ای از گره برداشته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=removeNodeProperty('tgt978eeeee',2);"
            " s=h.NumRemoveNodePropertySets;", (2, 1)),
        "removeRelationProperty": (
            removeRelationProperty,
            "removeRelationProperty\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ ویژگی‌ای از رابطه برداشته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=removeRelationProperty('tgt978ffffff',2);"
            " s=h.NumRemoveRelationPropertySets;", (2, 1)),
        "setNodeProperty": (
            setNodeProperty,
            "setNodeProperty\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ ویژگی‌ای برای گره نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=setNodeProperty('tgt978ggggggg',2);"
            " s=h.NumSetNodePropertySets;", (2, 1)),
        "setRelationProperty": (
            setRelationProperty,
            "setRelationProperty\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ ویژگی‌ای برای رابطه نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=setRelationProperty('tgt978hhhhhhhh',2);"
            " s=h.NumSetRelationPropertySets;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
