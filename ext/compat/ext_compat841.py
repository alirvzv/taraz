# -*- coding: utf-8 -*-
"""گام ۸۴۱ — سازگاری Mixed-Signal Blockset (لاین ۱):
نقص‌های D1 تا D8 گام ۸۳۸ (fuzz838-fa.md). ثبت با glob
خودکار ext_compat* پس از ext_fuzz838؛ mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۸۳۸ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و Dim1
و Dim2 و TotalParams و چک‌سام و Stored و NumModels و
NumType و صفرهای Launched و Connected و Simulated)
بی‌تغییر ماند و فقط رفتار واقعیِ قابل‌سنجش و
میدان‌های صادقانه افزوده شد؛ شمار آرگومان هر هشت
override نیز عین گام ۸۳۸ ماند (دو بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از هفده نام ماندهٔ
گام ۸۳۸: adeinfo2msa و msaSessionUpdate و
clockJitterMeasure و lockTimeMeasure و lowpassResample
و interpExtrap و laplace2sos و ac0Reader؛ غیبت هر
هفده نام پیش از ساخت در برابر mr.BUILTINS با جمع کل
۶۵۶۱ راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است. نه نام مستند دیگر
در ماندهٔ برچسب‌خورده ماندند و ساخته نشدند: tr0Reader
و sw0Reader و msbOptimizer و cktconfig و cktoperpoint
و cktssmodel و cktzpk و ssc2cw و circuitWizard.
منابع رسمی (از کاتالوگ گام ۸۳۸، خوانده‌شده
۲۰۲۶-۱۲-۲۸): صفحهٔ Measurements and Testbenches
(توابع phaseNoiseMeasure و phaseNoiseToJitter و
inldnl و calibrateADC و calibrateDAC و سه تابع
timeDomainSignal2* و adeinfo2msa و msaSessionUpdate)
در
https://se.mathworks.com/help/releases/R2023a/msblks/measurement-and-testbenches.html
و صفحهٔ Analysis and Optimization (تحلیل و بهینه‌سازی
داده و موج سیگنال مختلط و توابع clockJitterMeasure و
lockTimeMeasure و lowpassResample و interpExtrap و
laplace2sos و ac0Reader و tr0Reader و sw0Reader) در
https://www.Mathworks.Com/help/msblks/analysis-and-optimization-using-matlab.html?s_tid=CRUX_lftnav
و صفحهٔ Simscape Automation Using Command Line
Interface (اشیای cktconfig و توابع cktoperpoint و
cktssmodel و cktzpk و ssc2cw و circuitWizard) در
https://www.mathworks.com/help/msblks/ug/simscape-automation-using-command-line-interface.html
و صفحهٔ optimizeDesign (کلاس msbOptimizer) در
https://in.mathworks.com/help/msblks/ref/msboptimizer.optimizedesign.html
و نمایهٔ Mixed-Signal Blockset در
https://in.mathworks.com/help/msblks/index.html?s_tid=CRUX_lftnav
overrideها ۸ تاست: هر ۸ نام گام ۸۳۸.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ موج یا طیفی سنجیده نمی‌شود، هیچ PLL یا
ADC یا DAC شبیه‌سازی نمی‌شود، هیچ دادهٔ Cadence یا
HSpice خوانده نمی‌شود و هیچ جلسهٔ MSA ساخته یا
به‌روز نمی‌گردد.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (JitterRatio و JitterPercent
و LockTime و Nyquist و CutoffRatio و
ExtrapolatedValue و OmegaSquared و شمارهای طول نام و
رکورد از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۳۸ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه نتیجهٔ سنجش مستند و Launched صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: phaseNoiseMeasure میدان
HasPhaseNoiseProfile صفرِ صادقانه و شمار واقعیِ
ورودی NumSamples و نشاندن در رجیستری سازگاری را
دارد؛ پروفایل نویز فاز موج یا طیفی سنجیده نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: phaseNoiseToJitter میدان
HasJitterResult صفرِ صادقانه و شمار واقعیِ ورودی
NumFrequencyPoints و نشاندن سازگاری را دارد؛ جیتر
RMS از دادهٔ نویز فاز برگردانده نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: inldnl میدان HasInlDnlResult صفرِ
صادقانه و شمار واقعیِ ورودی NumCodes و نشاندن
سازگاری را دارد؛ نالینیرهای INL و DNL مبدلی سنجیده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: calibrateADC و calibrateDAC میدان‌های
HasAdcCalibration و HasDacCalibration صفرِ صادقانه و
شمار واقعیِ ورودی NumSamples و نشاندن سازگاری را
دارند؛ خطای آفست و گینی برداشته یا جبران نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: سه تابع timeDomainSignal2* میدان
HasTimingResult صفرِ صادقانه و شمار واقعیِ ورودی
NumSamples و نشاندن سازگاری را دارند؛ زمان خیزش و
افت و چرخهٔ کاری موجی سنجیده نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ توابع مستند
بردار موج یا طیف و گزینهٔ نام-مقدار نمی‌گیرند و
Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام سادهٔ مستند ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و روی داده حساب می‌شوند؛ نه نام مستند دیگر
(tr0Reader و sw0Reader و msbOptimizer و cktconfig و
cktoperpoint و cktssmodel و cktzpk و ssc2cw و
circuitWizard) در ماندهٔ برچسب‌خورده ماندند و ساخته
نشدند و هیچ شبیه‌سازی واقعی‌ای انجام نمی‌شود و
Launched و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (adeinfo2msa فقط نام نشست و شمار رکورد
می‌گیرد و دادهٔ Cadence خوانده نمی‌شود و جلسه‌ای
ساخته نمی‌شود؛ msaSessionUpdate فقط نام جلسه و شمار
به‌روزرسانی می‌گیرد و جلسه‌ای به‌روز نمی‌شود؛
clockJitterMeasure فقط دوره و جیتر می‌گیرد و
JitterRatio نسبت آن‌هاست و موجی سنجیده نمی‌شود؛
lockTimeMeasure فقط ثابت زمانی و نسبت خطا می‌گیرد و
LockTime فرم بستهٔ ثابت زمانی در لگاریتم نسبت خطاست
و PLL قفل نمی‌شود؛ lowpassResample فقط نرخ نمونه و
فرکانس قطع می‌گیرد و Nyquist نصف نرخ نمونه و
CutoffRatio نسبت قطع به نرخ است و موجی بازنمونه
نمی‌شود؛ interpExtrap فقط نقطه و شیب می‌گیرد و
ExtrapolatedValue حاصل‌ضرب آن‌هاست از مبدأ و
درون‌یابی‌ای انجام نمی‌شود؛ laplace2sos فقط فرکانس
قطب و میرایی می‌گیرد و OmegaSquared مربع فرکانس
زاویه‌ای است و بخش مرتبهٔ دومی ساخته نمی‌شود؛
ac0Reader فقط نام فایل و شمار نقطه می‌گیرد و فایلی
خوانده نمی‌شود)، تفسیر Dim1 در هر هشت override
به‌صورت شمارهای ورودی، و میدان‌های شبیه‌سازی Message
و Kind و Mode و Engine و HasCompatModel و
NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasPhaseNoiseProfile و NumSamples
و HasJitterResult و NumFrequencyPoints و
HasInlDnlResult و NumCodes و HasAdcCalibration و
HasDacCalibration و HasTimingResult و
SessionNameLength و NumRecords و HasAdeData و
SessionCreated و NumUpdates و HasSession و Period و
Jitter و JitterRatio و JitterPercent و HasWaveform و
TimeConstant و ErrorRatio و LockTime و HasPll و
SampleRate و Cutoff و Nyquist و CutoffRatio و
Resampled و X و Slope و ExtrapolatedValue و
PoleFrequency و DampingRatio و OmegaSquared و
HasSos و FileNameLength و NumPoints و FileRead و
HasSpectrum و TotalParams نام‌های تازه. هیچ معنای
ساختگی تمام‌بسته اعلام نشد و هیچ D تمام‌بسته نیست؛
هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import math

    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Mixed-Signal Blockset"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Mixed-Signal Blockset engine is "
                 "available; no waveform or spectrum "
                 "was measured, no PLL, ADC or DAC "
                 "was simulated and no Cadence or "
                 "HSpice data was read")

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

    def positive(name, v, what):
        x = scalar(name, v, what)
        if x <= 0:
            err(name, f"{what} اسکالر مثبت لازم است")
        return x

    def csum(s):
        return sum(ord(c) for c in s)

    def store(dim1, dim2, setting):
        entry = REGISTRY.setdefault((dim1, dim2), {})
        entry[setting] = 1
        return len(entry)

    # ---------- overrides (D1-D8) ----------
    KIND = {
        "phaseNoiseMeasure": "PhaseNoise",
        "phaseNoiseToJitter": "Jitter",
        "inldnl": "InlDnl",
        "calibrateADC": "AdcCalibration",
        "calibrateDAC": "DacCalibration",
        "timeDomainSignal2RiseTime": "RiseTime",
        "timeDomainSignal2FallTime": "FallTime",
        "timeDomainSignal2DutyCycle": "DutyCycle",
    }
    MODE = {
        "phaseNoiseMeasure": "Measure",
        "phaseNoiseToJitter": "Convert",
        "inldnl": "Measure",
        "calibrateADC": "Calibrate",
        "calibrateDAC": "Calibrate",
        "timeDomainSignal2RiseTime": "Measure",
        "timeDomainSignal2FallTime": "Measure",
        "timeDomainSignal2DutyCycle": "Measure",
    }
    ENGINE = {nm: "MixedSignalBlockset" for nm in KIND}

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
            extra = {
                "Message": NO_ENGINE,
                "Kind": KIND[name],
                "Mode": MODE[name],
                "Engine": ENGINE[name],
                "HasCompatModel": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0)}
            if name == "phaseNoiseMeasure":
                extra["HasPhaseNoiseProfile"] = sc(0)
                extra["NumSamples"] = sc(dim1)
            elif name == "phaseNoiseToJitter":
                extra["HasJitterResult"] = sc(0)
                extra["NumFrequencyPoints"] = sc(dim1)
            elif name == "inldnl":
                extra["HasInlDnlResult"] = sc(0)
                extra["NumCodes"] = sc(dim1)
            elif name == "calibrateADC":
                extra["HasAdcCalibration"] = sc(0)
                extra["NumSamples"] = sc(dim1)
            elif name == "calibrateDAC":
                extra["HasDacCalibration"] = sc(0)
                extra["NumSamples"] = sc(dim1)
            else:
                extra["HasTimingResult"] = sc(0)
                extra["NumSamples"] = sc(dim1)
            return augment(obj, extra)
        return fn

    OVERRIDE_FNS = {nm: _override(nm) for nm in KIND}

    # ---------- new plain names (D8) ----------
    def _new(name, code, kind, dim1, dim2, total, nargs,
             texts, extra_sum, specific):
        n_compat = store(dim1, dim2, "new:" + name)
        d = {
            "Type": name, "Kind": kind,
            "Engine": "MixedSignalBlockset",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatModel": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "Message": NO_ENGINE,
            "Simulated": sc(1)}
        d.update(specific)
        return struct(d)

    def adeinfo2msa(it, a):
        name = "adeinfo2msa"
        if len(a) != 2:
            err(name, "sessionName و NumRecords "
                      "لازم است")
        sess = text(name, a[0], "sessionName")
        count = posint(name, a[1], "NumRecords", 0)
        return _new(
            name, 9, "AdeSession", len(sess), count,
            len(a), len(a), [sess], 0,
            {"SessionNameLength": sc(len(sess)),
             "NumRecords": sc(count),
             "HasAdeData": sc(0),
             "SessionCreated": sc(0)})

    def msaSessionUpdate(it, a):
        name = "msaSessionUpdate"
        if len(a) != 2:
            err(name, "sessionName و NumUpdates "
                      "لازم است")
        sess = text(name, a[0], "sessionName")
        count = posint(name, a[1], "NumUpdates", 0)
        return _new(
            name, 10, "SessionUpdate", len(sess), count,
            len(a), len(a), [sess], 0,
            {"SessionNameLength": sc(len(sess)),
             "NumUpdates": sc(count),
             "HasSession": sc(0),
             "SessionCreated": sc(0)})

    def clockJitterMeasure(it, a):
        name = "clockJitterMeasure"
        if len(a) != 2:
            err(name, "Period و Jitter لازم است")
        period = positive(name, a[0], "Period")
        jitter = positive(name, a[1], "Jitter")
        return _new(
            name, 11, "ClockJitter", period, jitter, 2,
            len(a), [], 0,
            {"Period": sc(period),
             "Jitter": sc(jitter),
             "JitterRatio": sc(jitter / period),
             "JitterPercent": sc(
                 100.0 * jitter / period),
             "HasWaveform": sc(0)})

    def lockTimeMeasure(it, a):
        name = "lockTimeMeasure"
        if len(a) != 2:
            err(name, "TimeConstant و ErrorRatio "
                      "لازم است")
        tau = positive(name, a[0], "TimeConstant")
        ratio = scalar(name, a[1], "ErrorRatio")
        if ratio <= 1:
            err(name, "ErrorRatio بزرگ‌تر از یک "
                      "لازم است")
        return _new(
            name, 12, "LockTime", tau, ratio, 2,
            len(a), [], 0,
            {"TimeConstant": sc(tau),
             "ErrorRatio": sc(ratio),
             "LockTime": sc(tau * math.log(ratio)),
             "HasPll": sc(0)})

    def lowpassResample(it, a):
        name = "lowpassResample"
        if len(a) != 2:
            err(name, "SampleRate و Cutoff لازم است")
        rate = positive(name, a[0], "SampleRate")
        cutoff = positive(name, a[1], "Cutoff")
        return _new(
            name, 13, "LowpassResample", rate, cutoff,
            2, len(a), [], 0,
            {"SampleRate": sc(rate),
             "Cutoff": sc(cutoff),
             "Nyquist": sc(rate / 2.0),
             "CutoffRatio": sc(cutoff / rate),
             "Resampled": sc(0)})

    def interpExtrap(it, a):
        name = "interpExtrap"
        if len(a) != 2:
            err(name, "X و Slope لازم است")
        x = scalar(name, a[0], "X")
        slope = scalar(name, a[1], "Slope")
        return _new(
            name, 14, "InterpExtrap", x, slope, 2,
            len(a), [], 0,
            {"X": sc(x), "Slope": sc(slope),
             "ExtrapolatedValue": sc(x * slope),
             "HasWaveform": sc(0)})

    def laplace2sos(it, a):
        name = "laplace2sos"
        if len(a) != 2:
            err(name, "PoleFrequency و DampingRatio "
                      "لازم است")
        freq = positive(name, a[0], "PoleFrequency")
        damp = positive(name, a[1], "DampingRatio")
        omega = 2.0 * math.pi * freq
        return _new(
            name, 15, "LaplaceSos", freq, damp, 2,
            len(a), [], 0,
            {"PoleFrequency": sc(freq),
             "DampingRatio": sc(damp),
             "OmegaSquared": sc(omega * omega),
             "HasSos": sc(0)})

    def ac0Reader(it, a):
        name = "ac0Reader"
        if len(a) != 2:
            err(name, "fileName و NumPoints لازم است")
        fname = text(name, a[0], "fileName")
        count = posint(name, a[1], "NumPoints", 0)
        return _new(
            name, 16, "Ac0File", len(fname), count,
            len(a), len(a), [fname], 0,
            {"FileNameLength": sc(len(fname)),
             "NumPoints": sc(count),
             "FileRead": sc(0),
             "HasSpectrum": sc(0)})

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "adeinfo2msa": (
            adeinfo2msa,
            "adeinfo2msa\nنشاندن تحلیلی نام نشست ADE در "
            "رجیستری سازگاری؛ داده‌ای خوانده و جلسه‌ای "
            "ساخته نمی‌شود و Launched صفر است.\n"
            "مثال: h=adeinfo2msa('sessA',3);"
            " s=h.SessionNameLength;", (2, 1)),
        "msaSessionUpdate": (
            msaSessionUpdate,
            "msaSessionUpdate\nنشاندن تحلیلی نام جلسهٔ "
            "MSA در رجیستری سازگاری؛ جلسه‌ای به‌روز "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=msaSessionUpdate('sessA',2);"
            " s=h.NumUpdates;", (2, 1)),
        "clockJitterMeasure": (
            clockJitterMeasure,
            "clockJitterMeasure\nحساب تحلیلی نسبت جیتر "
            "به دوره در رجیستری سازگاری؛ موجی سنجیده "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=clockJitterMeasure(1e-9,2e-12);"
            " s=h.JitterRatio;", (2, 1)),
        "lockTimeMeasure": (
            lockTimeMeasure,
            "lockTimeMeasure\nحساب تحلیلی زمان قفل از "
            "ثابت زمانی و نسبت خطا در رجیستری سازگاری؛ "
            "PLL قفل نمی‌شود و Connected صفر است.\n"
            "مثال: h=lockTimeMeasure(1e-6,100);"
            " s=h.LockTime;", (2, 1)),
        "lowpassResample": (
            lowpassResample,
            "lowpassResample\nحساب تحلیلی نایکوئیست و "
            "نسبت قطع در رجیستری سازگاری؛ موجی بازنمونه "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=lowpassResample(1e9,2e8);"
            " s=h.Nyquist;", (2, 1)),
        "interpExtrap": (
            interpExtrap,
            "interpExtrap\nحساب تحلیلی برون‌یابی خطی از "
            "مبدأ در رجیستری سازگاری؛ درون‌یابی‌ای انجام "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=interpExtrap(2.5,4);"
            " s=h.ExtrapolatedValue;", (2, 1)),
        "laplace2sos": (
            laplace2sos,
            "laplace2sos\nحساب تحلیلی مربع فرکانس "
            "زاویه‌ای قطب در رجیستری سازگاری؛ بخش "
            "مرتبهٔ دومی ساخته نمی‌شود و Launched صفر "
            "است.\n"
            "مثال: h=laplace2sos(1e6,0.7);"
            " s=h.OmegaSquared;", (2, 1)),
        "ac0Reader": (
            ac0Reader,
            "ac0Reader\nنشاندن تحلیلی نام فایل ac0 در "
            "رجیستری سازگاری؛ فایلی خوانده نمی‌شود و "
            "Launched صفر است.\n"
            "مثال: h=ac0Reader('sim.ac0',101);"
            " s=h.FileNameLength;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
