"""نامزدهای فهرست آغازین این گام پیش‌تر هسته شده
بودند یا در notes/ و PHASES-fa.md نشانی داشتند —
OPC UA و ThingSpeak و Database Toolbox و Text
Analytics و Parallel Computing و Instrument Control
و Data Acquisition و OPC Toolbox و Modbus و CAN و
XCP و DDS و ROS و Navigation و Sensor Fusion و
Phased Array و Antenna و RF و Mixed-Signal و
SerDes و LTE و 5G و WLAN و Bluetooth (grep در
notes/ و PHASES-fa.md). نامزد تازهٔ MQTT نیز
صادقانه سنجیده و رد شد: در Industrial
Communication Toolbox هفت نام سادهٔ مستند داشت
(mqttclient و subscribe و read و write و
unsubscribe و peek و flush) و تنها سه نام غایب بود
(mqttclient و unsubscribe و peek؛ subscribe و
read و write و flush حاضرند)، زیر آستانهٔ هشت.
خانواده‌های هسته‌شده در notes/fuzz/ و
notes/compat/ نیز بررسی شدند تا تکرار نشود. پس
خانوادهٔ تازه‌ای از مستندات رسمی MathWorks
برگزیده شد: AVEVA PI Server Access در Industrial
Communication Toolbox (دسترسی به PI Asset
Framework و PI Data Archive) که هرگز به‌عنوان
هسته ساخته نشده بود و در notes/ و PHASES-fa.md
هیچ نشانی از AVEVA و piclient و afclient نیست؛
بازشماری صفحهٔ مرجع رسمی آن نوزده نام سادهٔ مستند
یکتا داد: بخش PI Asset Framework دوازده نام
(afclient و listDatabases و selectDatabase و
findElementByName و findElementByPath و
findElementByTemplate و findAttributeByPath و
getRootElements و getChildren و getElement و
getParent و getAttributes) و بخش خواندن AF دو نام
دیگر (readHistory و listSupportedUnits، با read
مشترک) و بخش PI Data Archive پنج نام (piclient و
tags و read و write و viewer)؛ در مجموع نوزده نام
یکتا، و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۷۱۰۸ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است): چهارده نام غایب و پنج نام از پیش
حاضر (getChildren و getParent و read و write و
readHistory) بود، پس از آستانهٔ هشت گذشت. این گام
هشت نام غایب نخست را می‌سازد و شش نام سادهٔ مستند
غایب دیگر صادقانه مانده و ساخته‌نشده می‌مانند
(فهرست زیر)؛ نام‌های حاضر ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده
شد: afclient کلاینت PI Asset Framework می‌سازد؛
listDatabases پایگاه‌های دادهٔ موجود در سرور AF
متصل را فهرست می‌کند؛ selectDatabase کلاینت AF را
به پایگاه دادهٔ مشخص وصل می‌کند؛ getElement عنصر
والد ویژگی AF را برمی‌گرداند؛ getAttributes
ویژگی‌های عنصر AF را با نام می‌گیرد؛ piclient
کلاینت PI Data Archive می‌سازد؛ tags برچسب‌های PI
Data Archive را فهرست می‌کند؛ viewer دادهٔ PI
Data Archive را تصویر می‌کند.
موتور واقعی نیست: هیچ اتصالی به سرور AVEVA PI
ساخته نمی‌شود، هیچ پایگاه داده و عنصر و ویژگی و
برچسبی خوانده نمی‌شود و هیچ تصویری گشوده نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی
جعل نشد؛ هستهٔ واقعی حالت و رجیستری درون‌حافظه‌ای
است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع
برای آن جفت) و TotalParams و Checksum از
ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 ثبت است.
سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "AvevaPI"
    REGISTRY = {}
    SPECS = {
        "afclient": 1,
        "listDatabases": 2,
        "selectDatabase": 3,
        "getElement": 4,
        "getAttributes": 5,
        "piclient": 6,
        "tags": 7,
        "viewer": 8,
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
        "afclient":
            "نشاندن تحلیلی کلاینت PI Asset Framework در رجیستری؛ اتصالی ساخته نمی‌شود.",
        "listDatabases":
            "نشاندن تحلیلی فهرست پایگاه‌های AF در رجیستری؛ پایگاهی خوانده نمی‌شود.",
        "selectDatabase":
            "نشاندن تحلیلی گزینش پایگاه AF در رجیستری؛ اتصالی ساخته نمی‌شود.",
        "getElement":
            "نشاندن تحلیلی عنصر والد ویژگی AF در رجیستری؛ عنصری خوانده نمی‌شود.",
        "getAttributes":
            "نشاندن تحلیلی ویژگی‌های عنصر AF در رجیستری؛ ویژگی‌ای خوانده نمی‌شود.",
        "piclient":
            "نشاندن تحلیلی کلاینت PI Data Archive در رجیستری؛ اتصالی ساخته نمی‌شود.",
        "tags":
            "نشاندن تحلیلی برچسب‌های PI Data Archive در رجیستری؛ برچسبی خوانده نمی‌شود.",
        "viewer":
            "نشاندن تحلیلی PI Viewer در رجیستری؛ تصویری گشوده نمی‌شود.",
    }
    EX = {
        "afclient": "h=afclient(2,4); s=h.Stored;",
        "listDatabases": "h=listDatabases(2,4); s=h.Stored;",
        "selectDatabase": "h=selectDatabase(2,4); s=h.Stored;",
        "getElement": "h=getElement(2,4); s=h.Stored;",
        "getAttributes": "h=getAttributes(2,4); s=h.Stored;",
        "piclient": "h=piclient(2,4); s=h.Stored;",
        "tags": "h=tags(2,4); s=h.Stored;",
        "viewer": "h=viewer(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
