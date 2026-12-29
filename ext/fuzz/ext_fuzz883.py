"""گام ۸۸۳ — هستهٔ Predictive Maintenance Toolbox (لاین ۲).

نامزدهای ماندهٔ فهرست fuzz867 به ترتیب سنجیده شدند و
شش نامزد نخست صادقانه رد شدند، چون هیچ‌یک به آستانهٔ
هشت نام سادهٔ مستند غایب نرسید: Apple iOS Sensors
دوازده نام سادهٔ مستند رسمی دارد (mobiledev و
mobiledevlist و accellog و angvellog و magfieldlog و
orientlog و poslog و discardlogs و readMobileSensorData
و readAudio و camera و snapshot) که هر دوازده از پیش
حاضرند (هستهٔ Android Sensors گام ۸۶۷ و سازگاری
گام ۸۷۰)، پس شمار غایبش صفر است؛ LEGO MINDSTORMS NXT
مرجع تابع سادهٔ رسمی MathWorks ندارد و پشتیبانی آن
Simulinkی است (جعبه‌ابزار RWTH شخص ثالث است)، پس
شمارش صفر است؛ Arduino Hardware هسته‌اش از پیش ساخته
شده و هر سیزده نام بررسی‌شده‌اش (arduino و
configurePin و writeDigitalPin و readDigitalPin و
writePWMVoltage و readVoltage و writePWMDutyCycle و
scanI2CBus و device و servo و ultrasonic و
readTemperature و readHumidity) حاضر است، پس شمار
غایبش صفر است؛ ARM Cortex-A نام سادهٔ مستند ندارد و
تنها دو نام فضای‌نامی codertarget.arm_cortex_a.runQemu
و codertarget.arm_cortex_a.stopQemu را دارد، پس شمار
ساده‌اش صفر است؛ Altera SoC تنها یک نام سادهٔ مستند
دارد (alterasoclib) و بقیه بلوک Simulink است، پس
شمار غایبش یک است؛ و Xilinx Zynq تنها یک نام سادهٔ
ویژه دارد (zynqlib) و بقیهٔ نام‌هایش از SoC Blockset
و HDL Coder عمومی‌اند، پس شمار غایب ویژه‌اش یک است.
نامزد بعدی، Predictive Maintenance Toolbox، در
PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز
به‌عنوان هسته ساخته نشده بود و به آستانه رسید، پس
نامزدهای بعدی (Trading Toolbox و OPC Toolbox و
Simulink Desktop Real-Time و Phased Array System
Toolbox، هر چهار صفرذکر) لازم نشدند و به پس از این
گام موکول ماندند. بازشماری نام‌های مستند رسمی
MathWorks چهل‌وچهار نام ساده داد و پیش از ساخت در
برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی
۶۷۳۲ بود و با لاین‌های موازی در حرکت است؛ افزودهٔ این
فایل دقیقاً ۸ است): بیست‌ودو نام غایب بودند و
بیست‌ودو نام از پیش حاضر بودند. این گام هشت نام هسته
را می‌سازد و چهارده نام مستند دیگر غایب و در مانده
است و ساخته نشد: findSimilar و diagnosticFeatures و
meanDifferenceModel و rpmtrack و rainflow و pkurtosis
و pentropy و modalfrf و reliabilitySurvivalModel و
monotonicity و prognosability و trendability و
saveRULModelForCoder و loadRULModelForCoder. قرارداد
هر نام از مستندات رسمی MathWorks خوانده شد:
simulationEnsembleDatastore دادهٔ ensemble شبیه‌سازی
را برای مدیریت و پردازش نگه می‌دارد؛
hashSimilarityModel مدل شباهت ویژگی هش‌شده برای
برآورد عمر مفید باقی‌مانده است؛ pairwiseSimilarityModel
مدل شباهت زوجی برای برآورد عمر مفید باقی‌مانده است؛
residualSimilarityModel مدل شباهت مانده برای برآورد
عمر مفید باقی‌مانده است؛ exponentialDegradationModel
مدل تخریب نمایی برای برآورد عمر مفید باقی‌مانده است؛
linearDegradationModel مدل تخریب خطی برای برآورد عمر
مفید باقی‌مانده است؛ covariateSurvivalModel مدل بقای
مخاطرهٔ متناسب برای برآورد عمر مفید باقی‌مانده است؛ و
predictRUL عمر مفید باقی‌ماندهٔ یک جزء آزمایشی را
برآورد می‌کند. موتور واقعی نیست: هیچ دادهٔ ensembleای
خوانده نمی‌شود، هیچ مدلی برازش نمی‌شود، هیچ عمر مفیدی
پیش‌بینی نمی‌شود و Launched و Connected همیشه صفرند و
هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای آن
جفت) و TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا
D8 fuzz883-fa.md ثبت است. سیم‌کشی با glob خودکار
ext_*.py در mr.py است؛ mr.py دست نخورد و وابستگی
تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Predictive Maintenance Toolbox"
    REGISTRY = {}
    SPECS = {
        "simulationEnsembleDatastore": 1,
        "hashSimilarityModel": 2,
        "pairwiseSimilarityModel": 3,
        "residualSimilarityModel": 4,
        "exponentialDegradationModel": 5,
        "linearDegradationModel": 6,
        "covariateSurvivalModel": 7,
        "predictRUL": 8,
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
        "simulationEnsembleDatastore":
            "نشاندن تحلیلی datastore ensemble شبیه‌سازی در رجیستری؛ داده‌ای خوانده نمی‌شود.",
        "hashSimilarityModel":
            "نشاندن تحلیلی مدل شباهت هش در رجیستری؛ مدلی برازش نمی‌شود.",
        "pairwiseSimilarityModel":
            "نشاندن تحلیلی مدل شباهت زوجی در رجیستری؛ مدلی برازش نمی‌شود.",
        "residualSimilarityModel":
            "نشاندن تحلیلی مدل شباهت مانده در رجیستری؛ مدلی برازش نمی‌شود.",
        "exponentialDegradationModel":
            "نشاندن تحلیلی مدل تخریب نمایی در رجیستری؛ مدلی برازش نمی‌شود.",
        "linearDegradationModel":
            "نشاندن تحلیلی مدل تخریب خطی در رجیستری؛ مدلی برازش نمی‌شود.",
        "covariateSurvivalModel":
            "نشاندن تحلیلی مدل بقای هم‌متغیر در رجیستری؛ مدلی برازش نمی‌شود.",
        "predictRUL":
            "نشاندن تحلیلی پیش‌بینی عمر مفید در رجیستری؛ عمر مفیدی پیش‌بینی نمی‌شود.",
    }
    EX = {
        "simulationEnsembleDatastore": "h=simulationEnsembleDatastore(2,4); s=h.Stored;",
        "hashSimilarityModel": "h=hashSimilarityModel(2,4); s=h.Stored;",
        "pairwiseSimilarityModel": "h=pairwiseSimilarityModel(2,4); s=h.Stored;",
        "residualSimilarityModel": "h=residualSimilarityModel(2,4); s=h.Stored;",
        "exponentialDegradationModel": "h=exponentialDegradationModel(2,4); s=h.Stored;",
        "linearDegradationModel": "h=linearDegradationModel(2,4); s=h.Stored;",
        "covariateSurvivalModel": "h=covariateSurvivalModel(2,4); s=h.Stored;",
        "predictRUL": "h=predictRUL(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
