# -*- coding: utf-8 -*-
"""گام ۹۳۴ — سازگاری Powertrain Blockset (لاین ۱):
نقص‌های D1 تا D8 گام ۹۳۱ (fuzz931-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz931؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۳۱ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۳۱ ماند (دو بُعد
تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از مانده‌های گام ۹۳۱
و خانوادهٔ MDF همان صفحهٔ رسمی Vehicle Dynamics and
Scenarios و مستندات رسمی MDF: mdf و channelList و
saveAttachment و mdfDatastore و partition و
numpartitions (شش ماندهٔ گام ۹۳۱) و mdfWrite و
mdfCreate؛ غیبت هر هشت نام پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۹۳۲ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است. دو نام مستند دیگر همان خانواده
(mdfAddChannelGroupMetadata و combine) صادقانه غایب
ماندند و ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(نشانی‌ها در notes/compat/compat934-fa.md): mdf به
اطلاعات درون فایل MDF دسترسی می‌دهد (توصیه‌نشده)؛
channelList اطلاعات گروه‌ها و کانال‌های موجود MDF را
می‌دهد (توصیه‌نشده)؛ saveAttachment پیوست را از فایل
MDF ذخیره می‌کند (توصیه‌نشده)؛ mdfDatastore دیتااستور
مجموعهٔ فایل‌های MDF است؛ partition دیتااستور MDF را
بخش‌بندی می‌کند؛ numpartitions شمار بخش‌های دیتااستور
MDF است؛ mdfWrite دادهٔ جدول زمانی را در فایل MDF
می‌نویسد؛ و mdfCreate فایل MDF تازه می‌سازد. بیش از
این ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۳۱.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ فایل MDF خوانده یا نوشته یا ساخته یا مرتب
یا نهایی نمی‌شود، هیچ فراداده یا دادهٔ کانالی گرفته یا
خوانده نمی‌شود، هیچ پیوستی ذخیره نمی‌شود، هیچ
دیتااستوری ساخته یا بخش‌بندی نمی‌شود و هیچ نمایشی
انجام نمی‌شود و HasPowertrainEngineAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۳۱ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه فراداده یا دادهٔ مستند فایل MDF و Launched صفر
ماند و سنجاق ماند.
D2 نیمه‌بسته: mdfInfo میدان HasAccessedMdfMetadata
صفرِ صادقانه و شمار واقعیِ ورودی
NumAccessedMdfMetadataSets و نشاندن سازگاری را دارد؛
فرادادهٔ فایل MDF دسترسی یا ساخته نمی‌شود و Launched
صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: mdfChannelGroupInfo و mdfChannelInfo
میدان HasGotChannelGroupMetadata و
HasGotChannelMetadata صفرِ صادقانه و شمار واقعیِ
ورودی NumGotChannelGroupMetadataSets و
NumGotChannelMetadataSets و نشاندن سازگاری را دارند؛
فرادادهٔ گروه کانال یا کانالی گرفته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: mdfRead میدان HasReadChannelData
صفرِ صادقانه و شمار واقعیِ ورودی
NumReadChannelDataSets و نشاندن سازگاری را دارد؛
دادهٔ کانالی از فایل MDF خوانده نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: mdfSaveAttachment میدان
HasSavedAttachments صفرِ صادقانه و شمار واقعیِ ورودی
NumSavedAttachmentSets و نشاندن سازگاری را دارد؛
پیوست جاسازی‌شده‌ای ذخیره نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D6 نیمه‌بسته: mdfSort و mdfFinalize میدان
HasSortedMdfFiles و HasFinalizedMdfFiles صفرِ
صادقانه و شمار واقعیِ ورودی NumSortedMdfFiles و
NumFinalizedMdfFiles و نشاندن سازگاری را دارند؛ فایل
MDF بر پایهٔ ASAM مرتب یا نهایی نمی‌شود و Launched
صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: mdfVisualize میدان
HasVisualizedChannelData صفرِ صادقانه و شمار واقعیِ
ورودی NumVisualizedChannelDataSets و میدان
NumNameValuePairs صفرِ صادقانه و نشاندن سازگاری را
دارد؛ دادهٔ کانالی نمایش داده نمی‌شود و آرگومان فایل
و کانال مستند گرفته نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده و هم‌خانوادهٔ گام
۹۳۱ ساخته شد و نشاننده‌های تازه واقعاً در رجیستری
سازگاری می‌نشینند و روی داده حساب می‌شوند؛ دو نام
مستند دیگر صادقانه غایب ماندند و هیچ موتور
Powertrain یا MDF واقعی برقرار نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ فایل MDF دسترسی یا نوشته یا ساخته نمی‌شود،
کانالی فهرست نمی‌شود، پیوستی ذخیره نمی‌شود و
دیتااستوری ساخته یا بخش‌بندی یا شمارش نمی‌شود)،
تفسیر Dim1 در هر هشت override به‌صورت شمارهای ورودی،
و میدان‌های شبیه‌سازی Message و Kind و Mode و Engine
و HasCompatPowertrain و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasPowertrainEngineAccess و HasAccessedMdfMetadata و
NumAccessedMdfMetadataSets و
HasGotChannelGroupMetadata و
NumGotChannelGroupMetadataSets و HasGotChannelMetadata
و NumGotChannelMetadataSets و HasReadChannelData و
NumReadChannelDataSets و HasSavedAttachments و
NumSavedAttachmentSets و HasSortedMdfFiles و
NumSortedMdfFiles و HasFinalizedMdfFiles و
NumFinalizedMdfFiles و HasVisualizedChannelData و
NumVisualizedChannelDataSets و TargetNameLength و
NumAccessedMdfFiles و HasAccessedMdfFile و
MdfFilesAccessed و NumListedChannelSets و
HasListedChannels و ChannelSetsListed و
NumSavedAttachmentFiles و HasSavedAttachmentFile و
AttachmentFilesSaved و NumCreatedMdfDatastores و
HasCreatedMdfDatastore و MdfDatastoresCreated و
NumPartitionedDatastores و HasPartitionedDatastore و
DatastoresPartitioned و NumCountedPartitions و
HasCountedPartitions و PartitionsCounted و
NumWrittenMdfFiles و HasWrittenMdfFile و
MdfFilesWritten و NumCreatedMdfFiles و
HasCreatedMdfFile و MdfFilesCreated و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Powertrain Blockset"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Powertrain or MDF engine "
                 "is available; no MDF file was read, "
                 "written, created, sorted or "
                 "finalized, no metadata or channel "
                 "data was obtained, read or "
                 "visualized, no attachment was saved, "
                 "and no datastore was created or "
                 "partitioned")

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
        "mdfInfo": "mdfInfo",
        "mdfChannelGroupInfo": "mdfChannelGroupInfo",
        "mdfChannelInfo": "mdfChannelInfo",
        "mdfRead": "mdfRead",
        "mdfSaveAttachment": "mdfSaveAttachment",
        "mdfSort": "mdfSort",
        "mdfFinalize": "mdfFinalize",
        "mdfVisualize": "mdfVisualize",
    }
    MODE = {
        "mdfInfo": "MdfInfo",
        "mdfChannelGroupInfo": "ChannelGroupInfo",
        "mdfChannelInfo": "ChannelInfo",
        "mdfRead": "MdfRead",
        "mdfSaveAttachment": "SaveAttachment",
        "mdfSort": "MdfSort",
        "mdfFinalize": "MdfFinalize",
        "mdfVisualize": "MdfVisualize",
    }
    ENGINE = {nm: "Powertrain" for nm in KIND}
    SPECIFIC = {
        "mdfInfo": (
            "HasAccessedMdfMetadata",
            "NumAccessedMdfMetadataSets"),
        "mdfChannelGroupInfo": (
            "HasGotChannelGroupMetadata",
            "NumGotChannelGroupMetadataSets"),
        "mdfChannelInfo": (
            "HasGotChannelMetadata",
            "NumGotChannelMetadataSets"),
        "mdfRead": (
            "HasReadChannelData",
            "NumReadChannelDataSets"),
        "mdfSaveAttachment": (
            "HasSavedAttachments",
            "NumSavedAttachmentSets"),
        "mdfSort": (
            "HasSortedMdfFiles",
            "NumSortedMdfFiles"),
        "mdfFinalize": (
            "HasFinalizedMdfFiles",
            "NumFinalizedMdfFiles"),
        "mdfVisualize": (
            "HasVisualizedChannelData",
            "NumVisualizedChannelDataSets"),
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
                "HasCompatPowertrain": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasPowertrainEngineAccess": sc(0),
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
            "Engine": "Powertrain",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatPowertrain": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasPowertrainEngineAccess": sc(0),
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

    mdf = _prop(
        "mdf", 9,
        "NumAccessedMdfFiles",
        "HasAccessedMdfFile", "MdfFilesAccessed")
    channelList = _prop(
        "channelList", 10,
        "NumListedChannelSets",
        "HasListedChannels", "ChannelSetsListed")
    saveAttachment = _prop(
        "saveAttachment", 11,
        "NumSavedAttachmentFiles",
        "HasSavedAttachmentFile",
        "AttachmentFilesSaved")
    mdfDatastore = _prop(
        "mdfDatastore", 12,
        "NumCreatedMdfDatastores",
        "HasCreatedMdfDatastore",
        "MdfDatastoresCreated")
    partition = _prop(
        "partition", 13,
        "NumPartitionedDatastores",
        "HasPartitionedDatastore",
        "DatastoresPartitioned")
    numpartitions = _prop(
        "numpartitions", 14,
        "NumCountedPartitions",
        "HasCountedPartitions", "PartitionsCounted")
    mdfWrite = _prop(
        "mdfWrite", 15,
        "NumWrittenMdfFiles",
        "HasWrittenMdfFile", "MdfFilesWritten")
    mdfCreate = _prop(
        "mdfCreate", 16,
        "NumCreatedMdfFiles",
        "HasCreatedMdfFile", "MdfFilesCreated")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "mdf": (
            mdf,
            "mdf\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ اطلاعات فایل MDF دسترسی نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=mdf('tgt934a',2);"
            " s=h.NumAccessedMdfFiles;", (2, 1)),
        "channelList": (
            channelList,
            "channelList\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ گروه یا کانالی فهرست نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=channelList('tgt934bb',2);"
            " s=h.NumListedChannelSets;", (2, 1)),
        "saveAttachment": (
            saveAttachment,
            "saveAttachment\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ پیوستی ذخیره نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=saveAttachment('tgt934ccc',2);"
            " s=h.NumSavedAttachmentFiles;", (2, 1)),
        "mdfDatastore": (
            mdfDatastore,
            "mdfDatastore\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ دیتااستوری ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=mdfDatastore('tgt934dddd',2);"
            " s=h.NumCreatedMdfDatastores;", (2, 1)),
        "partition": (
            partition,
            "partition\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ دیتااستوری بخش‌بندی نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=partition('tgt934eeeee',2);"
            " s=h.NumPartitionedDatastores;", (2, 1)),
        "numpartitions": (
            numpartitions,
            "numpartitions\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ بخشی شمارش نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=numpartitions('tgt934ffffff',2);"
            " s=h.NumCountedPartitions;", (2, 1)),
        "mdfWrite": (
            mdfWrite,
            "mdfWrite\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ داده‌ای در فایل MDF نوشته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=mdfWrite('tgt934ggggggg',2);"
            " s=h.NumWrittenMdfFiles;", (2, 1)),
        "mdfCreate": (
            mdfCreate,
            "mdfCreate\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ فایل MDF ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=mdfCreate('tgt934hhhhhhhh',2);"
            " s=h.NumCreatedMdfFiles;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
