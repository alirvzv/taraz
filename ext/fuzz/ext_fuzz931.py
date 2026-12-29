"""نامزد نخست صف، Powertrain Blockset، هرگز به‌عنوان
هسته ساخته نشده بود؛ در گام ۷۲۶ با آستانهٔ کهنهٔ بیست
نام رد شده بود و در گام ۷۷۰ در گروه بلاک‌ست‌های
Motor/Powertrain/Vehicle/Aerospace سه نام ساده برایش
شمرده شده بود. بازشماری نام‌های سادهٔ مستند آن در
صفحهٔ رسمی MathWorks «Vehicle Dynamics and Scenarios»
از Powertrain Blockset — توابع MDF و دیتااستور MDF —
به‌همراه virtualVehicleComposer بیست نام داد و پیش از
ساخت در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل
هنگام بررسی ۶۹۱۶ بود و با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است): چهارده نام غایب
و شش نام از پیش حاضر بودند (read و readall و preview
و reset و hasdata و virtualVehicleComposer)، پس از
آستانهٔ هشت گذشت و برداشت پیشین «کم‌نام ساده» با این
بازشماری روش‌ها اصلاح شد. این گام هشت نام هسته را
می‌سازد و شش نام مستند دیگر غایب و در مانده است و
ساخته نشد: mdf و channelList و saveAttachment و
mdfDatastore و partition و numpartitions. نامزدهای
بعدی صف نیاز به بازشماری نیافتند چون نخستین نامزد
گذشت، اما وضعیتشان در notes جست‌وجو شد: Automated
Driving Toolbox هستهٔ گام ۵۶۲، Robotics System
Toolbox گام ۵۴۲، UAV Toolbox گام ۵۵۴، Navigation
Toolbox گام ۵۳۸، Sensor Fusion and Tracking Toolbox
گام‌های ۴۶۲ و ۷۰۶، Antenna Toolbox گام‌های ۵۱۴ و
۷۱۸، RF Toolbox گام‌های ۴۳۰ و ۵۱۸، Phased Array
System Toolbox گام ۸۸۷، Mixed-Signal Blockset گام
۸۳۸، SerDes Toolbox گام ۷۲۲، Signal Integrity
Toolbox گام ۸۳۰، Battery (Simscape Battery) گام ۸۳۴،
Simulink Fault Analyzer گام ۸۴۲ و Requirements
Toolbox گام ۸۱۰ همگی پیش‌تر هسته شده‌اند و Motor
Control Blockset در گام ۸۹۱ با شش نام مستند همه
mcb.* نقطه‌دار و صفر نام ساده ثبت شده است. قرارداد هر
نام از مستندات رسمی MathWorks خوانده شد: mdfInfo به
فرادادهٔ فایل MDF دسترسی می‌دهد یا آن را می‌سازد؛
mdfChannelGroupInfo فرادادهٔ گروه کانال و
mdfChannelInfo فرادادهٔ کانال را از فایل MDF می‌گیرد؛
mdfRead دادهٔ کانال را از فایل MDF می‌خواند؛
mdfSaveAttachment فایل‌های پیوست جاسازی‌شده را از
فایل MDF ذخیره می‌کند؛ mdfSort فایل MDF را بر پایهٔ
استانداردهای ASAM مرتب می‌کند؛ mdfFinalize فایل MDF
را بر پایهٔ استانداردهای ASAM نهایی می‌کند؛ و
mdfVisualize دادهٔ کانال فایل MDF را نمایش می‌دهد.
موتور واقعی نیست: هیچ فایل MDF خوانده یا نوشته یا
مرتب یا نهایی نمی‌شود، هیچ فراداده یا دادهٔ کانالی
گرفته نمی‌شود، هیچ پیوستی ذخیره و هیچ نمایشی انجام
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای
آن جفت) و TotalParams و Checksum از ورودی‌ها با فرم
بسته بازمحاسبه می‌شوند، با Simulated یک. این مرز در
D1 تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در
mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Powertrain Blockset"
    REGISTRY = {}
    SPECS = {
        "mdfInfo": 1,
        "mdfChannelGroupInfo": 2,
        "mdfChannelInfo": 3,
        "mdfRead": 4,
        "mdfSaveAttachment": 5,
        "mdfSort": 6,
        "mdfFinalize": 7,
        "mdfVisualize": 8,
    }

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def sc(x):
        return np.array([[float(x)]])

    def struct(d):
        return StructArray(list(d), [[d]])

    def posint(name, v, what, lo):
        arr = np.asarray(v, dtype=float)
        if arr.size != 1 or not np.isfinite(arr).all():
            err(name, f"{what} اسکالر متناهی لازم است")
        x = float(arr.ravel()[0])
        if x != int(x) or x < lo:
            err(name, f"{what} عدد صحیح دست‌کم {lo} لازم است")
        return int(x)

    def make(name):
        code = SPECS[name]

        def fn(it, a):
            if len(a) != 2:
                err(name, "شمار آرگومان نادرست است")
            dim1 = posint(name, a[0], "Dim1", 1)
            dim2 = posint(name, a[1], "Dim2", 0)
            total = dim1 * dim2 + dim1 + dim2
            checksum = (code * 100000 + dim1 * 1000
                        + dim2 * 10 + total)
            REGISTRY[(name, dim1, dim2)] = checksum
            n_models = sum(
                1 for (_, d1, d2) in REGISTRY
                if d1 == dim1 and d2 == dim2)
            n_type = sum(
                1 for (nm, d1, d2) in REGISTRY
                if d1 == dim1 and d2 == dim2
                and nm == name)
            return struct({
                "Type": name,
                "TypeCode": sc(code),
                "NumArgs": sc(len(a)),
                "Dim1": sc(dim1),
                "Dim2": sc(dim2),
                "TotalParams": sc(total),
                "Checksum": sc(checksum),
                "Stored": sc(1),
                "NumModels": sc(n_models),
                "NumType": sc(n_type),
                "Launched": sc(0), "Connected": sc(0),
                "Simulated": sc(1)})
        return fn

    DESC = {
        "mdfInfo":
            "نشاندن تحلیلی دسترسی یا ساخت فرادادهٔ فایل MDF در رجیستری؛ فایلی خوانده نمی‌شود.",
        "mdfChannelGroupInfo":
            "نشاندن تحلیلی گرفتن فرادادهٔ گروه کانال MDF در رجیستری؛ فراداده‌ای گرفته نمی‌شود.",
        "mdfChannelInfo":
            "نشاندن تحلیلی گرفتن فرادادهٔ کانال MDF در رجیستری؛ فراداده‌ای گرفته نمی‌شود.",
        "mdfRead":
            "نشاندن تحلیلی خواندن دادهٔ کانال فایل MDF در رجیستری؛ داده‌ای خوانده نمی‌شود.",
        "mdfSaveAttachment":
            "نشاندن تحلیلی ذخیرهٔ پیوست جاسازی‌شدهٔ فایل MDF در رجیستری؛ پیوستی ذخیره نمی‌شود.",
        "mdfSort":
            "نشاندن تحلیلی مرتب‌سازی فایل MDF بر پایهٔ ASAM در رجیستری؛ فایلی مرتب نمی‌شود.",
        "mdfFinalize":
            "نشاندن تحلیلی نهایی‌کردن فایل MDF بر پایهٔ ASAM در رجیستری؛ فایلی نهایی نمی‌شود.",
        "mdfVisualize":
            "نشاندن تحلیلی نمایش دادهٔ کانال فایل MDF در رجیستری؛ نمایشی انجام نمی‌شود.",
    }
    EX = {
        "mdfInfo": "h=mdfInfo(2,4); s=h.Stored;",
        "mdfChannelGroupInfo": "h=mdfChannelGroupInfo(2,4); s=h.Stored;",
        "mdfChannelInfo": "h=mdfChannelInfo(2,4); s=h.Stored;",
        "mdfRead": "h=mdfRead(2,4); s=h.Stored;",
        "mdfSaveAttachment": "h=mdfSaveAttachment(2,4); s=h.Stored;",
        "mdfSort": "h=mdfSort(2,4); s=h.Stored;",
        "mdfFinalize": "h=mdfFinalize(2,4); s=h.Stored;",
        "mdfVisualize": "h=mdfVisualize(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
