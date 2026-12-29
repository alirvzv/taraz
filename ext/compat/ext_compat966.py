# -*- coding: utf-8 -*-
"""گام ۹۶۶ — سازگاری Wireless Network (لاین ۱):
نقص‌های D1 تا D8 گام ۹۶۳ (fuzz963-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz963؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۶۳ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۶۳ ماند (دو بُعد
تحلیلی).
شش نام مستند غایب ماندهٔ گام ۹۶۳
(nodeMobilityConstantVelocity و wirelessPacket و
nodePositionRandom و nodePositionGrid و nrGNB و nrUE)
همه گرفته شد و برای رسیدن به هشت نام تازه، دو نام
مستند دیگر همان خانواده از صفحهٔ رسمی MathWorks
«Modeling and Analysis of Wireless Networks» افزوده
شد: wirelessNetworkViewer و
wirelessNetworkEventTracer؛ غیبت هر هشت نام پیش از
ساخت در برابر mr.BUILTINS با جمع کل ۷۰۶۰
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است. دو نام مستند دیگر همان
صفحه (wirelessTrafficViewer و wirelessIQLogger)
صادقانه غایب ماندند و ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(نشانی در notes/compat/compat966-fa.md):
nodeMobilityConstantVelocity مدل تحرک سرعت ثابت را
پیاده می‌کند؛ wirelessPacket ساختار بستهٔ بی‌سیم خالی
می‌سازد؛ nodePositionRandom موقعیت‌های تصادفی گره
تولید می‌کند؛ nodePositionGrid موقعیت گره‌ها را در
شبکهٔ مستطیلی تولید می‌کند؛ nrGNB و nrUE گره‌های
استاندارد (جعبه‌ابزار 5G) مدل‌سازی شبکهٔ بی‌سیم‌اند؛
wirelessNetworkViewer گره‌های شبکهٔ بی‌سیم را همراه
تحرکشان نمایش می‌دهد؛ و wirelessNetworkEventTracer
رویدادهای شبکه چون ارسال و دریافت بسته را برای تحلیل
بعدی ثبت می‌کند. بیش از این ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۶۳.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ شبکهٔ بی‌سیمی شبیه‌سازی نمی‌شود، هیچ
الگوی ترافیکی تولید نمی‌شود، هیچ مدل تحرکی پیاده یا
اجرا نمی‌شود، هیچ بسته یا گرهٔ استانداردی ساخته
نمی‌شود، هیچ موقعیتی تولید و هیچ رویدادی ثبت و هیچ
نمایشی گشوده نمی‌شود و HasWirelessNetworkAccess صفر
است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۶۳ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شبیه‌ساز شبکهٔ بی‌سیم مستند و Connected صفر ماند و
سنجاق ماند.
D2 نیمه‌بسته: networkTrafficOnOff میدان
HasGeneratedOnOffTraffic صفرِ صادقانه و شمار واقعیِ
ورودی NumOnOffTrafficSets و نشاندن سازگاری را دارد؛
هیچ الگوی ترافیک On-Off تولید نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: networkTrafficVoIP میدان
HasGeneratedVoIPTraffic صفرِ صادقانه و شمار واقعیِ
ورودی NumVoIPTrafficSets و نشاندن سازگاری را دارد؛
هیچ الگوی ترافیک VoIP تولید نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D4 نیمه‌بسته: networkTrafficVideoConference میدان
HasGeneratedVideoConferenceTraffic صفرِ صادقانه و
شمار واقعیِ ورودی NumVideoConferenceTrafficSets و
نشاندن سازگاری را دارد؛ هیچ الگوی ترافیک
ویدئوکنفرانس تولید نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D5 نیمه‌بسته: networkTrafficFTP میدان
HasGeneratedFTPTraffic صفرِ صادقانه و شمار واقعیِ
ورودی NumFTPTrafficSets و نشاندن سازگاری را دارد؛
هیچ الگوی ترافیک FTP تولید نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D6 نیمه‌بسته: networkTrafficFTPModel1 میدان
HasGeneratedFTPModel1Traffic صفرِ صادقانه و شمار
واقعیِ ورودی NumFTPModel1TrafficSets و نشاندن
سازگاری را دارد؛ هیچ الگوی ترافیک مدل ۱ FTP تولید
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: nodeMobilityRandomWalk میدان
HasImplementedRandomWalkMobility صفرِ صادقانه و شمار
واقعیِ ورودی NumRandomWalkSets و نشاندن سازگاری را
دارد؛ هیچ مدل تحرک گام تصادفی دوبعدی پیاده نمی‌شود و
آرگومان‌های مستند گزینه‌های مدل و ترافیک گرفته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: nodeMobilityRandomWaypoint میدان
HasImplementedRandomWaypointMobility صفرِ صادقانه و
شمار واقعیِ ورودی NumRandomWaypointSets و نشاندن
سازگاری را دارد و هشت نام مستند تازهٔ خانواده ساخته
شد و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ دو نام مستند دیگر
صادقانه غایب ماندند و هیچ موتور شبکهٔ بی‌سیم واقعی
در کار نیست و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ هیچ بسته یا گره‌ای ساخته، هیچ موقعیتی تولید
و هیچ رویدادی ثبت و هیچ نمایشی گشوده نمی‌شود)، تفسیر
Dim1 در هر هشت override به‌صورت شمارهای ورودی، و
میدان‌های شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatStreaming و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasWirelessNetworkAccess و
HasSimulatedWirelessNetwork و NumWirelessSimulatorSets و
HasGeneratedOnOffTraffic و NumOnOffTrafficSets و
HasGeneratedVoIPTraffic و NumVoIPTrafficSets و
HasGeneratedVideoConferenceTraffic و
NumVideoConferenceTrafficSets و HasGeneratedFTPTraffic و
NumFTPTrafficSets و HasGeneratedFTPModel1Traffic و
NumFTPModel1TrafficSets و
HasImplementedRandomWalkMobility و NumRandomWalkSets و
HasImplementedRandomWaypointMobility و
NumRandomWaypointSets و TargetNameLength و
NumConstantVelocitySets و
HasImplementedConstantVelocityMobility و
ConstantVelocitySetsSet و NumWirelessPacketSets و
HasCreatedWirelessPacket و WirelessPacketSetsSet و
NumNodePositionRandomSets و
HasGeneratedRandomNodePositions و
NodePositionRandomSetsSet و NumNodePositionGridSets و
HasGeneratedGridNodePositions و
NodePositionGridSetsSet و NumNrGNBSets و
HasCreatedNrGNB و NrGNBSetsSet و NumNrUESets و
HasCreatedNrUE و NrUESetsSet و
NumWirelessNetworkViewerSets و HasViewedWirelessNetwork و
WirelessNetworkViewerSetsSet و
NumWirelessEventTracerSets و
HasTracedWirelessNetworkEvents و
WirelessEventTracerSetsSet و TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Wireless Network"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no wireless network engine is "
                 "available; no wireless network was "
                 "simulated, no traffic pattern was "
                 "generated, no mobility model was "
                 "implemented or run, no packet or "
                 "standard node was created, no node "
                 "position was generated and no event "
                 "was traced or viewed")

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
        "wirelessNetworkSimulator": "wirelessNetworkSimulator",
        "networkTrafficOnOff": "networkTrafficOnOff",
        "networkTrafficVoIP": "networkTrafficVoIP",
        "networkTrafficVideoConference": "networkTrafficVideoConference",
        "networkTrafficFTP": "networkTrafficFTP",
        "networkTrafficFTPModel1": "networkTrafficFTPModel1",
        "nodeMobilityRandomWalk": "nodeMobilityRandomWalk",
        "nodeMobilityRandomWaypoint": "nodeMobilityRandomWaypoint",
    }
    MODE = {
        "wirelessNetworkSimulator": "Simulator",
        "networkTrafficOnOff": "OnOff",
        "networkTrafficVoIP": "VoIP",
        "networkTrafficVideoConference": "VideoConference",
        "networkTrafficFTP": "FTP",
        "networkTrafficFTPModel1": "FTPModel1",
        "nodeMobilityRandomWalk": "RandomWalk",
        "nodeMobilityRandomWaypoint": "RandomWaypoint",
    }
    ENGINE = {nm: "WirelessNetwork" for nm in KIND}
    SPECIFIC = {
        "wirelessNetworkSimulator": (
            "HasSimulatedWirelessNetwork",
            "NumWirelessSimulatorSets"),
        "networkTrafficOnOff": (
            "HasGeneratedOnOffTraffic",
            "NumOnOffTrafficSets"),
        "networkTrafficVoIP": (
            "HasGeneratedVoIPTraffic",
            "NumVoIPTrafficSets"),
        "networkTrafficVideoConference": (
            "HasGeneratedVideoConferenceTraffic",
            "NumVideoConferenceTrafficSets"),
        "networkTrafficFTP": (
            "HasGeneratedFTPTraffic",
            "NumFTPTrafficSets"),
        "networkTrafficFTPModel1": (
            "HasGeneratedFTPModel1Traffic",
            "NumFTPModel1TrafficSets"),
        "nodeMobilityRandomWalk": (
            "HasImplementedRandomWalkMobility",
            "NumRandomWalkSets"),
        "nodeMobilityRandomWaypoint": (
            "HasImplementedRandomWaypointMobility",
            "NumRandomWaypointSets"),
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
                "HasWirelessNetworkAccess": sc(0),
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
            "Engine": "WirelessNetwork",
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
            "HasWirelessNetworkAccess": sc(0),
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

    nodeMobilityConstantVelocity = _prop(
        "nodeMobilityConstantVelocity", 9,
        "NumConstantVelocitySets",
        "HasImplementedConstantVelocityMobility",
        "ConstantVelocitySetsSet")
    wirelessPacket = _prop(
        "wirelessPacket", 10,
        "NumWirelessPacketSets",
        "HasCreatedWirelessPacket",
        "WirelessPacketSetsSet")
    nodePositionRandom = _prop(
        "nodePositionRandom", 11,
        "NumNodePositionRandomSets",
        "HasGeneratedRandomNodePositions",
        "NodePositionRandomSetsSet")
    nodePositionGrid = _prop(
        "nodePositionGrid", 12,
        "NumNodePositionGridSets",
        "HasGeneratedGridNodePositions",
        "NodePositionGridSetsSet")
    nrGNB = _prop(
        "nrGNB", 13,
        "NumNrGNBSets",
        "HasCreatedNrGNB",
        "NrGNBSetsSet")
    nrUE = _prop(
        "nrUE", 14,
        "NumNrUESets",
        "HasCreatedNrUE",
        "NrUESetsSet")
    wirelessNetworkViewer = _prop(
        "wirelessNetworkViewer", 15,
        "NumWirelessNetworkViewerSets",
        "HasViewedWirelessNetwork",
        "WirelessNetworkViewerSetsSet")
    wirelessNetworkEventTracer = _prop(
        "wirelessNetworkEventTracer", 16,
        "NumWirelessEventTracerSets",
        "HasTracedWirelessNetworkEvents",
        "WirelessEventTracerSetsSet")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "nodeMobilityConstantVelocity": (
            nodeMobilityConstantVelocity,
            "nodeMobilityConstantVelocity\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ مدل تحرک سرعت ثابت پیاده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=nodeMobilityConstantVelocity('tgt966a',2);"
            " s=h.NumConstantVelocitySets;", (2, 1)),
        "wirelessPacket": (
            wirelessPacket,
            "wirelessPacket\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ ساختار بستهٔ بی‌سیم خالی ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=wirelessPacket('tgt966bb',2);"
            " s=h.NumWirelessPacketSets;", (2, 1)),
        "nodePositionRandom": (
            nodePositionRandom,
            "nodePositionRandom\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ موقعیت تصادفی گره‌ای تولید نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=nodePositionRandom('tgt966ccc',2);"
            " s=h.NumNodePositionRandomSets;", (2, 1)),
        "nodePositionGrid": (
            nodePositionGrid,
            "nodePositionGrid\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ موقعیت شبکه‌ای گره‌ای تولید نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=nodePositionGrid('tgt966dddd',2);"
            " s=h.NumNodePositionGridSets;", (2, 1)),
        "nrGNB": (
            nrGNB,
            "nrGNB\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ گرهٔ استاندارد nrGNB ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=nrGNB('tgt966eeeee',2);"
            " s=h.NumNrGNBSets;", (2, 1)),
        "nrUE": (
            nrUE,
            "nrUE\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ گرهٔ استاندارد nrUE ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=nrUE('tgt966ffffff',2);"
            " s=h.NumNrUESets;", (2, 1)),
        "wirelessNetworkViewer": (
            wirelessNetworkViewer,
            "wirelessNetworkViewer\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ گره‌های شبکهٔ بی‌سیم نمایش داده نمی‌شوند و Launched و Connected صفرند.\n"
            "مثال: h=wirelessNetworkViewer('tgt966ggggggg',2);"
            " s=h.NumWirelessNetworkViewerSets;", (2, 1)),
        "wirelessNetworkEventTracer": (
            wirelessNetworkEventTracer,
            "wirelessNetworkEventTracer\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ رویداد شبکه‌ای ثبت نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=wirelessNetworkEventTracer('tgt966hhhhhhhh',2);"
            " s=h.NumWirelessEventTracerSets;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
