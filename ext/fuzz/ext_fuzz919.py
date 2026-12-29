"""نامزدهای صف گام ۹۱۵ به ترتیب بازشمرده شدند و
کنار رفتند: Simulink Design Optimization با پنج نام
سادهٔ مستند که چهار نامش غایب است (setup حاضر و
restore و evalRequirement و prepareToDeploy و
updateIOData غایب؛ بقیه sdo.* نقطه‌دار)؛ Motor
Control Blockset با صفر نام سادهٔ مستند (فقط بلوک)؛
GPU Coder با هشت نام سادهٔ مستند و هر هشت غایب
(codegen و gpucoder و cudaMemoryManager و half و
selectdata و stencilfun و analyzeNetworkForCodegen و
cnncodegen) که از آستانهٔ هشت نمی‌گذرد و مانده‌ای
نمی‌گذارد؛ Simulink Check با یک نام سادهٔ مستند
غایب (modeladvisor؛ بقیه Advisor.* و ModelAdvisor.*
نقطه‌دار)؛ Simulink Test با هشت نام سادهٔ روشی
مستند که هفت نامش غایب و simulate حاضر است
(loadSystem و createTemporaryFolder و
createSimulationInput و assumeSignalsMatch و
assertSignalsMatch و fatalAssertSignalsMatch و
verifySignalsMatch غایب)؛ و Vision HDL Toolbox با
چهار نام سادهٔ مستند غایب (pixelcontrolstruct و
pixelcontrolsignals و getparamfromfrm2pix و
visionhdllib؛ بقیه visionhdl.* نقطه‌دار و بلوک).
نامزد بعدی، Deep Learning HDL Toolbox، هرگز
به‌عنوان هسته ساخته نشده بود (در گام ۸۵۱ نقطه‌دار و
بلوکی رد شده بود) و بازشماری نام‌های سادهٔ مستند آن
در صفحه‌های رسمی MathWorks — استقرار شبکه روی FPGA،
سفارشی‌سازی پردازندهٔ یادگیری عمیق، کوانتیزاسیون
INT8 و یکپارچه‌سازی سامانهٔ هستهٔ IP — سی‌وسه نام
داد و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۸۶۸ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً
۸ است): بیست‌ونه نام غایب و چهار نام از پیش حاضر
بودند (compile و predict و release و quantize)، پس
از آستانهٔ هشت گذشت و برداشت پیشین «نقطه‌دار و
بلوکی» با این بازشماری روش‌ها اصلاح شد. این گام
هشت نام هسته را می‌سازد و بیست‌ویک نام مستند دیگر
غایب و در مانده است و ساخته نشد: loadInfoFromPlugin
و saveBitstreamInfoFile و getStatusRegisterList و
readStatusRegister و getExpectedPaddedInputData و
getUnpaddedOutputData و buildCalibrationBitstream و
deployCalibrationBitstream و
optimizeConfigurationForNetwork و getModuleProperty و
setModuleProperty و openCustomLayerModel و
registerCustomLayer و verifyCustomLayerModel و
prepareNetwork و calibrate و validate و
getInt8ToSingleConversionExponent و
getSingleToInt8ConversionExponent و resetState و
predictAndUpdateState. قرارداد هر نام از مستندات
رسمی MathWorks خوانده شد: dlquantizer شبکهٔ
یادگیری عمیق آموزش‌دیده را به نوع دادهٔ صحیح
هشت‌بیتی مقیاس‌شده کوانتیزه می‌کند؛
dlquantizationOptions گزینه‌های کوانتیزاسیون شبکهٔ
آموزش‌دیده را می‌سازد؛ deploy شبکهٔ عصبی مشخص را
روی برد FPGA مقصد مستقر می‌کند؛ activations نتیجهٔ
لایه‌های میانی شبکهٔ مستقرشده را می‌گیرد؛
validateConnection اتصال SSH و بیت‌استریم
مستقرشده را راستی‌آزمایی می‌کند؛ getBuildInfo
بهره‌برداری منابع بیت‌استریم را می‌گیرد؛
estimatePerformance تأخیر لایه‌به‌لایهٔ شبکه را
برآورد می‌کند؛ و estimateResources منابع لازم
پیکربندی بیت‌استریم سفارشی را برمی‌گرداند. موتور
واقعی نیست: هیچ شبکه‌ای کوانتیزه یا روی FPGA مستقر
نمی‌شود، هیچ اتصال SSH یا بیت‌استریمی در کار نیست،
هیچ فعال‌سازی یا برآوردی از سخت‌افزار خوانده
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری
این فرایند ذخیره می‌شود (Stored یک و NumModels شمار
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
    cat = "Deep Learning HDL Toolbox"
    REGISTRY = {}
    SPECS = {
        "dlquantizer": 1,
        "dlquantizationOptions": 2,
        "deploy": 3,
        "activations": 4,
        "validateConnection": 5,
        "getBuildInfo": 6,
        "estimatePerformance": 7,
        "estimateResources": 8,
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
        "dlquantizer":
            "نشاندن تحلیلی کوانتیزه‌ساز شبکه در رجیستری؛ شبکه‌ای کوانتیزه نمی‌شود.",
        "dlquantizationOptions":
            "نشاندن تحلیلی گزینه‌های کوانتیزاسیون در رجیستری؛ گزینه‌ای ساخته نمی‌شود.",
        "deploy":
            "نشاندن تحلیلی استقرار شبکه در رجیستری؛ شبکه‌ای روی FPGA مستقر نمی‌شود.",
        "activations":
            "نشاندن تحلیلی گرفتن فعال‌سازی لایه‌ها در رجیستری؛ نتیجه‌ای خوانده نمی‌شود.",
        "validateConnection":
            "نشاندن تحلیلی راستی‌آزمایی اتصال در رجیستری؛ اتصالی برقرار نمی‌شود.",
        "getBuildInfo":
            "نشاندن تحلیلی گرفتن بهره‌برداری منابع در رجیستری؛ بیت‌استریمی خوانده نمی‌شود.",
        "estimatePerformance":
            "نشاندن تحلیلی برآورد تأخیر لایه‌ها در رجیستری؛ برآورد سخت‌افزاری انجام نمی‌شود.",
        "estimateResources":
            "نشاندن تحلیلی برآورد منابع پیکربندی در رجیستری؛ منبعی برآورد نمی‌شود.",
    }
    EX = {
        "dlquantizer": "h=dlquantizer(2,4); s=h.Stored;",
        "dlquantizationOptions": "h=dlquantizationOptions(2,4); s=h.Stored;",
        "deploy": "h=deploy(2,4); s=h.Stored;",
        "activations": "h=activations(2,4); s=h.Stored;",
        "validateConnection": "h=validateConnection(2,4); s=h.Stored;",
        "getBuildInfo": "h=getBuildInfo(2,4); s=h.Stored;",
        "estimatePerformance": "h=estimatePerformance(2,4); s=h.Stored;",
        "estimateResources": "h=estimateResources(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
