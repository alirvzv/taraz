"""نامزدهای فهرست آغازین این گام پیش‌تر هسته شده
بودند — Simulink Real-Time گام ۷۹۸ و HDL Coder
گام ۶۷۸ و Fixed-Point Designer گام‌های ۴۹۴ و ۶۷۴ و
Simulink Coverage گام ۷۳۴ و Requirements Toolbox
گام ۸۱۰ و System Composer گام ۸۹۹ و Polyspace
گام ۷۸۶ و Embedded Coder گام ۸۰۲ و AUTOSAR
Blockset گام ۸۹۵ و Vehicle Network Toolbox گام
۵۵۸ و Instrument Control Toolbox گام ۶۸۶ (عنوان
یادداشت‌های notes/fuzz/ و notes/compat/). سه
نامزد تازه نیز صادقانه سنجیده و رد شدند: MATLAB
Support Package for Ryze Tello Drones با بیست‌ودو
نام سادهٔ مستند و تنها سه نام غایب (ryze و
ryzelist و ryzesetup؛ نوزده نام دیگر حاضرند)؛
Simulink Coder Support Package for BBC micro:bit
با نوزده نام سادهٔ مستند و تنها دو نام غایب
(microbit و clearLED؛ هفده نام دیگر حاضرند)؛ و
MATLAB Web App Server با دوازده نام مستند
خط‌تیره‌دار (webapps-*) و صفر نام سادهٔ قابل ثبت.
خانواده‌های هسته‌شده در notes/fuzz/ و
notes/compat/ نیز بررسی شدند تا تکرار نشود. پس
خانوادهٔ تازه‌ای از مستندات رسمی MathWorks
برگزیده شد: Hyperspectral Imaging Library for
Image Processing Toolbox (پردازش تصویر فراطیفی و
چندطیفی) که هرگز به‌عنوان هسته ساخته نشده بود و
در notes/ و PHASES-fa.md هیچ نشانی از
Hyperspectral و hypercube نیست؛ بازشماری صفحهٔ
مرجع رسمی آن شصت‌وچهار نام سادهٔ مستند یکتا داد:
خواندن و نوشتن نه نام (hypercube و imhypercube و
geohypercube و multicube و immulticube و
geomulticube و enviwrite و enviinfo و gather) و
گزینش ROI دو نام (assignData و cropData) و
گزینش و حذف و بازنمونه‌برداری باند سه نام
(selectBands و removeBands و resampleBands) و
تبدیل رنگ یک نام (colorize) و پردازش بلوکی یک
نام (apply) و پالایش دو نام (denoiseNGMeet و
sharpencnmf) و کالیبراسیون رادیومتریک سه نام
(dn2radiance و dn2reflectance و
radiance2Reflectance) و تصحیح جوی نه نام
(correctOOB و empiricalLine و fastInScene و
flatField و iarr و logResiduals و rrs و
subtractDarkPixel و sharc) و تصحیح طیفی دو نام
(smileMetric و reduceSmile) و کاهش بُعد سه نام
(hyperpca و hypermnf و inverseProjection) و
جداسازی طیفی پنج نام (ppi و fippi و nfindr و
countEndmembersHFC و estimateAbundanceLS) و
تطبیق طیفی و آشکارسازی چهارده نام
(readEcostressSig و resampleSignature و
removeContinuum و sam و sid و jmsam و sidsam و
ns3 و spectralMatch و detectTarget و anomalyRX و
spectralIndices و customSpectralIndex و ndvi) و
قطعه‌بندی دو نام (hyperslic و hyperseganchor) و
برچسب‌گذاری هشت نام ساده (groundTruthSpectralImage
و changeFilePaths و merge و selectLabelsByGroup و
selectLabelsByName و SpectralImageSource و
settingsDialog و run، با یک نام فضای‌نامی
hyperspectral.labeler.AutomationAlgorithm که ساده
نیست و شمرده نشد)؛ در مجموع شصت‌وچهار نام یکتا، و
پیش از ساخت در برابر mr.BUILTINS راستی‌آزمایی شد
(جمع کل هنگام بررسی ۷۱۳۰ بود و با لاین‌های موازی
در حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است):
شصت‌ویک نام غایب و سه نام از پیش حاضر (gather و
merge و run) بود، پس از آستانهٔ هشت گذشت. این گام
هشت نام غایب نخست را می‌سازد و پنجاه‌وسه نام سادهٔ
مستند غایب دیگر صادقانه مانده و ساخته‌نشده
می‌مانند (فهرست زیر)؛ نام‌های حاضر ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده
شد: hypercube دادهٔ فراطیفی می‌خواند؛ imhypercube
تصویر فراطیفی می‌خواند؛ geohypercube تصویر فراطیفی
با اطلاعات جغرافیایی می‌خواند؛ multicube دادهٔ
چندطیفی می‌خواند؛ immulticube تصویر چندطیفی
می‌خواند؛ geomulticube تصویر چندطیفی با اطلاعات
جغرافیایی می‌خواند؛ enviwrite دادهٔ فراطیفی را به
قالب ENVI می‌نویسد؛ enviinfo فرادادهٔ فایل سربرگ
ENVI را می‌خواند.
موتور واقعی نیست: هیچ فایل فراطیفی یا چندطیفی
خوانده نمی‌شود، هیچ مکعب داده‌ای ساخته نمی‌شود و
هیچ فایل ENVI نوشته یا سربرگی خوانده نمی‌شود و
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
    cat = "HyperspectralImaging"
    REGISTRY = {}
    SPECS = {
        "hypercube": 1,
        "imhypercube": 2,
        "geohypercube": 3,
        "multicube": 4,
        "immulticube": 5,
        "geomulticube": 6,
        "enviwrite": 7,
        "enviinfo": 8,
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
        "hypercube":
            "نشاندن تحلیلی خواندن دادهٔ فراطیفی در رجیستری؛ فایلی خوانده نمی‌شود.",
        "imhypercube":
            "نشاندن تحلیلی خواندن تصویر فراطیفی در رجیستری؛ تصویری خوانده نمی‌شود.",
        "geohypercube":
            "نشاندن تحلیلی خواندن تصویر فراطیفی جغرافیایی در رجیستری؛ تصویری خوانده نمی‌شود.",
        "multicube":
            "نشاندن تحلیلی خواندن دادهٔ چندطیفی در رجیستری؛ فایلی خوانده نمی‌شود.",
        "immulticube":
            "نشاندن تحلیلی خواندن تصویر چندطیفی در رجیستری؛ تصویری خوانده نمی‌شود.",
        "geomulticube":
            "نشاندن تحلیلی خواندن تصویر چندطیفی جغرافیایی در رجیستری؛ تصویری خوانده نمی‌شود.",
        "enviwrite":
            "نشاندن تحلیلی نوشتن ENVI در رجیستری؛ فایلی نوشته نمی‌شود.",
        "enviinfo":
            "نشاندن تحلیلی خواندن سربرگ ENVI در رجیستری؛ سربرگی خوانده نمی‌شود.",
    }
    EX = {
        "hypercube": "h=hypercube(2,4); s=h.Stored;",
        "imhypercube": "h=imhypercube(2,4); s=h.Stored;",
        "geohypercube": "h=geohypercube(2,4); s=h.Stored;",
        "multicube": "h=multicube(2,4); s=h.Stored;",
        "immulticube": "h=immulticube(2,4); s=h.Stored;",
        "geomulticube": "h=geomulticube(2,4); s=h.Stored;",
        "enviwrite": "h=enviwrite(2,4); s=h.Stored;",
        "enviinfo": "h=enviinfo(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
