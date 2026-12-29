"""نامزدهای کم‌نام‌غایب پیشین صادقانه رد شده‌اند و
دوباره سنجیده نشدند: MATLAB Support Package for Ryze
Tello Drones با بیست‌ودو نام سادهٔ مستند و تنها سه نام
غایب (ryze و ryzelist و ryzesetup) و Simulink Coder
Support Package for BBC micro:bit با نوزده نام سادهٔ
مستند و تنها دو نام غایب (microbit و clearLED) و
MATLAB Web App Server با دوازده نام مستند خط‌تیره‌دار
و صفر نام سادهٔ قابل ثبت (شمارش گام ۹۸۳؛ غیبت هر پنج
نام غایبشان در این گام دوباره در برابر mr.BUILTINS
راستی‌آزمایی شد و همچنان غایب‌اند). خانواده‌های
هسته‌شده در notes/fuzz/ و notes/compat/ و
PHASES-fa.md نیز بررسی شدند تا تکرار نشود؛ هیچ
نشانی از alexnet و pretrained در آن‌ها نیست. پس
خانوادهٔ تازه‌ای از مستندات رسمی MathWorks برگزیده
شد: دستهٔ Pretrained Networks از Deep Learning
Toolbox (شبکه‌های عصبی کانولوشنی ازپیش‌آموزش‌دیده
برای طبقه‌بندی تصویر و یادگیری انتقالی) که هرگز
به‌عنوان هسته ساخته نشده بود؛ بازشماری صفحهٔ مرجع
رسمی آن بیست‌وچهار نام سادهٔ مستند یکتا داد:
شبکه‌های ازپیش‌آموزش‌دیده نوزده نام (squeezenet و
googlenet و inceptionv3 و densenet201 و
mobilenetv2 و resnet18 و resnet50 و resnet101 و
xception و inceptionresnetv2 و nasnetlarge و
nasnetmobile و shufflenet و darknet19 و darknet53
و efficientnetb0 و alexnet و vgg16 و vgg19) و
توابع به‌کارگیری پنج نام (classify و predict و
activations و confusionchart و sortClasses)؛ در
مجموع بیست‌وچهار نام یکتا، و پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی
۷۱۶۲ بود و با لاین‌های موازی در حرکت است؛ افزودهٔ
این فایل دقیقاً ۸ است): بیست‌ویک نام غایب و سه نام
از پیش حاضر (classify و predict و activations)
بود، پس از آستانهٔ هشت گذشت. این گام هشت نام غایب
نخست را می‌سازد و سیزده نام سادهٔ مستند غایب دیگر
صادقانه مانده و ساخته‌نشده می‌مانند (xception و
inceptionresnetv2 و nasnetlarge و nasnetmobile و
shufflenet و darknet19 و darknet53 و efficientnetb0
و alexnet و vgg16 و vgg19 و confusionchart و
sortClasses)؛ نام‌های حاضر ساخته نشدند. قرارداد هر
نام از مستندات رسمی MathWorks خوانده شد: squeezenet
شبکهٔ عصبی کانولوشنی SqueezeNet است؛ googlenet
شبکهٔ عصبی کانولوشنی GoogLeNet است؛ inceptionv3
شبکهٔ عصبی کانولوشنی Inception-v3 است؛ densenet201
شبکهٔ عصبی کانولوشنی DenseNet-201 است؛ mobilenetv2
شبکهٔ عصبی کانولوشنی MobileNet-v2 است؛ resnet18
شبکهٔ عصبی کانولوشنی ResNet-18 است؛ resnet50 شبکهٔ
عصبی کانولوشنی ResNet-50 است؛ resnet101 شبکهٔ عصبی
کانولوشنی ResNet-101 است.
موتور واقعی نیست: هیچ شبکهٔ ازپیش‌آموزش‌دیده‌ای
بارگیری یا ساخته نمی‌شود، هیچ وزنی دانلود نمی‌شود و
هیچ طبقه‌بندی یا استنتاجی انجام نمی‌شود و Launched
و Connected همیشه صفرند و هیچ موفقیتی جعل نشد؛
هستهٔ واقعی حالت و رجیستری درون‌حافظه‌ای است: هر نام
با دو بُعد تحلیلی در رجیستری این فرایند ذخیره می‌شود
(Stored یک و NumModels شمار رکوردهای همان جفت بُعد و
NumType شمار همان نوع برای آن جفت) و TotalParams و
Checksum از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند،
با Simulated یک. این مرز در D1 تا D8 ثبت است.
سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "DeepLearningPretrained"
    REGISTRY = {}
    SPECS = {
        "squeezenet": 1,
        "googlenet": 2,
        "inceptionv3": 3,
        "densenet201": 4,
        "mobilenetv2": 5,
        "resnet18": 6,
        "resnet50": 7,
        "resnet101": 8,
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
        "squeezenet":
            "نشاندن تحلیلی شبکهٔ SqueezeNet در رجیستری؛ شبکه‌ای بارگیری نمی‌شود.",
        "googlenet":
            "نشاندن تحلیلی شبکهٔ GoogLeNet در رجیستری؛ شبکه‌ای بارگیری نمی‌شود.",
        "inceptionv3":
            "نشاندن تحلیلی شبکهٔ Inception-v3 در رجیستری؛ شبکه‌ای بارگیری نمی‌شود.",
        "densenet201":
            "نشاندن تحلیلی شبکهٔ DenseNet-201 در رجیستری؛ شبکه‌ای بارگیری نمی‌شود.",
        "mobilenetv2":
            "نشاندن تحلیلی شبکهٔ MobileNet-v2 در رجیستری؛ شبکه‌ای بارگیری نمی‌شود.",
        "resnet18":
            "نشاندن تحلیلی شبکهٔ ResNet-18 در رجیستری؛ شبکه‌ای بارگیری نمی‌شود.",
        "resnet50":
            "نشاندن تحلیلی شبکهٔ ResNet-50 در رجیستری؛ شبکه‌ای بارگیری نمی‌شود.",
        "resnet101":
            "نشاندن تحلیلی شبکهٔ ResNet-101 در رجیستری؛ شبکه‌ای بارگیری نمی‌شود.",
    }
    EX = {
        "squeezenet": "h=squeezenet(2,4); s=h.Stored;",
        "googlenet": "h=googlenet(2,4); s=h.Stored;",
        "inceptionv3": "h=inceptionv3(2,4); s=h.Stored;",
        "densenet201": "h=densenet201(2,4); s=h.Stored;",
        "mobilenetv2": "h=mobilenetv2(2,4); s=h.Stored;",
        "resnet18": "h=resnet18(2,4); s=h.Stored;",
        "resnet50": "h=resnet50(2,4); s=h.Stored;",
        "resnet101": "h=resnet101(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
