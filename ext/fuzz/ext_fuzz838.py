"""گام ۸۳۸ — هستهٔ Mixed-Signal Blockset (لاین ۲).

نامزدهای صفرذکر صادقانه رد شدند: Partial Differential
Equation Toolbox در PHASES-fa.md و DOCS-fa.md صفر بار
آمده، اما هسته‌اش در گام ۶۲۲ ساخته شد و createpde و
generateMesh و solvepde حاضرند؛ Phased Array System
Toolbox صفر بار آمده، اما نام‌های هسته‌اش چون steervec
و sensorcov و rangeangle از پیش حاضرند؛ Signal
Processing Toolbox صفر بار آمده، اما fft و filter و
fir1 حاضرند؛ DSP System Toolbox صفر بار آمده، اما
کلاس‌های هسته‌اش dsp.* نقطه‌دارند؛ GPU Coder صفر بار
آمده، اما API آن gpucoder.* نقطه‌دار است؛ Simulink
Coder صفر بار آمده، اما slbuild و rtwrebuild حاضرند؛
Model-Based Calibration Toolbox صفر بار آمده، اما
کلاس‌هایش mbcmodel.* و mbcdoe.* نقطه‌دارند و نام‌های
ساده‌اش روش‌های شیءند؛ و Simscape Multibody صفر بار
آمده، اما تنها دو نام سادهٔ مستند وارداتی دارد
(smimport و smexportonshape) و به هشت نمی‌رسد. در
برابر، Mixed-Signal Blockset در هر دو فایل صفر بار
آمده و هرگز ساخته نشده بود. از مستندات رسمی MathWorks
بیست‌وپنج نام سادهٔ مستند شمرده و پیش از ساخت در
برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی
۶۵۵۳ بود و با لاین‌های موازی در حرکت است؛ افزودهٔ این
فایل دقیقاً ۸ است): هر بیست‌وپنج نام غایب بود. این گام
هشت تابع سنجش و کالیبراسیون هسته را می‌سازد و هفده
نام مستند دیگر غایب و در مانده‌اند و ساخته نشدند:
adeinfo2msa و msaSessionUpdate و clockJitterMeasure و
lockTimeMeasure و lowpassResample و interpExtrap و
laplace2sos و ac0Reader و tr0Reader و sw0Reader و
msbOptimizer و cktconfig و cktoperpoint و cktssmodel
و cktzpk و ssc2cw و circuitWizard. قرارداد هر نام از
مستندات رسمی MathWorks خوانده شد: phaseNoiseMeasure
پروفایل نویز فاز سیگنال زمان یا فرکانس را می‌سنجد و
phaseNoiseToJitter از دادهٔ نویز فاز جیتر RMS فاز را
برمی‌گرداند؛ inldnl نالینیرهای INL و DNL مبدل داده را
می‌سنجد؛ calibrateADC خطای آفست و گین خروجی ADC را
برمی‌دارد و calibrateDAC ورودی DAC را برای همان
خطاها جبران می‌کند؛ و سه تابع timeDomainSignal2*
زمان خیزش و زمان افت و چرخهٔ کاری سیگنال حوزهٔ زمان
را می‌سنجند. موتور واقعی نیست: هیچ موج یا طیفی سنجیده
نمی‌شود، هیچ PLL یا ADC یا DAC شبیه‌سازی نمی‌شود، هیچ
دادهٔ Cadence یا HSpice خوانده نمی‌شود و Launched و
Connected همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ
واقعی حالت و رجیستری درحافظه است: هر نام با دو بُعد
تحلیلی در رجیستری این فرایند ذخیره می‌شود (Stored یک
و NumModels شمار رکوردهای همان جفت بُعد و NumType
شمار همان نوع برای آن جفت) و TotalParams و Checksum
از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 fuzz838-fa.md ثبت
است. سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Mixed-Signal Blockset"
    REGISTRY = {}
    SPECS = {
        "phaseNoiseMeasure": 1,
        "phaseNoiseToJitter": 2,
        "inldnl": 3,
        "calibrateADC": 4,
        "calibrateDAC": 5,
        "timeDomainSignal2RiseTime": 6,
        "timeDomainSignal2FallTime": 7,
        "timeDomainSignal2DutyCycle": 8,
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
        "phaseNoiseMeasure":
            "نشاندن تحلیلی سنجش نویز فاز در رجیستری؛ "
            "نویز فازی سنجیده نمی‌شود.",
        "phaseNoiseToJitter":
            "نشاندن تحلیلی تبدیل نویز فاز به جیتر در "
            "رجیستری؛ جیتری سنجیده نمی‌شود.",
        "inldnl":
            "نشاندن تحلیلی سنجش INL و DNL در رجیستری؛ "
            "نالینیرای سنجیده نمی‌شود.",
        "calibrateADC":
            "نشاندن تحلیلی کالیبراسیون ADC در رجیستری؛ "
            "کالیبراسیونی انجام نمی‌شود.",
        "calibrateDAC":
            "نشاندن تحلیلی کالیبراسیون DAC در رجیستری؛ "
            "کالیبراسیونی انجام نمی‌شود.",
        "timeDomainSignal2RiseTime":
            "نشاندن تحلیلی سنجش زمان خیزش در رجیستری؛ "
            "زمان خیزشی سنجیده نمی‌شود.",
        "timeDomainSignal2FallTime":
            "نشاندن تحلیلی سنجش زمان افت در رجیستری؛ "
            "زمان افتی سنجیده نمی‌شود.",
        "timeDomainSignal2DutyCycle":
            "نشاندن تحلیلی سنجش چرخهٔ کاری در رجیستری؛ "
            "چرخهٔ کاری سنجیده نمی‌شود.",
    }
    EX = {
        "phaseNoiseMeasure":
            "h=phaseNoiseMeasure(2,4); s=h.Stored;",
        "phaseNoiseToJitter":
            "h=phaseNoiseToJitter(2,4); s=h.Stored;",
        "inldnl": "h=inldnl(2,4); s=h.Stored;",
        "calibrateADC":
            "h=calibrateADC(2,4); s=h.Stored;",
        "calibrateDAC":
            "h=calibrateDAC(2,4); s=h.Stored;",
        "timeDomainSignal2RiseTime":
            "h=timeDomainSignal2RiseTime(2,4);"
            " s=h.Stored;",
        "timeDomainSignal2FallTime":
            "h=timeDomainSignal2FallTime(2,4);"
            " s=h.Stored;",
        "timeDomainSignal2DutyCycle":
            "h=timeDomainSignal2DutyCycle(2,4);"
            " s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
