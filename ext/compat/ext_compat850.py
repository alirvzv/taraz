# -*- coding: utf-8 -*-
"""گام ۸۵۰ — سازگاری DSP System Toolbox (لاین ۱):
نقص‌های D1 تا D8 گام ۸۴۷ (fuzz847-fa.md). ثبت با glob
خودکار ext_compat* پس از ext_fuzz847؛ mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۸۴۷ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و Dim1
و Dim2 و TotalParams و چک‌سام و Stored و NumModels و
NumType و صفرهای Launched و Connected و Simulated)
بی‌تغییر ماند و فقط رفتار واقعیِ قابل‌سنجش و
میدان‌های صادقانه افزوده شد؛ شمار آرگومان هر هشت
override نیز عین گام ۸۴۷ ماند (دو بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks، هشت‌تای نخست از
شانزده نام ماندهٔ گام ۸۴۷: designoptions و
validstructures و setspecs و designFracDelayFIR و
fircband و fireqint و firlpnorm و firpr2chfb؛ غیبت هر
شانزده نام پیش از ساخت در برابر mr.BUILTINS با جمع کل
۶۵۹۶ راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است. هشت نام مستند
دیگر در ماندهٔ برچسب‌خورده ماندند و ساخته نشدند:
iirlpnorm و designHighpassFIR و designBandpassFIR و
designBandstopFIR و designHighpassIIR و
designBandpassIIR و designBandstopIIR و filterBuilder.
منابع رسمی (از کاتالوگ گام ۸۴۷، خوانده‌شده
۲۰۲۶-۱۲-۲۸): فهرست توابع DSP System Toolbox در
https://UK.mathworks.com/help/releases/R2023a/dsp/referencelist.html?type=function
و صفحهٔ طراحی فیلتر در
https://www.mathworks.com/help/releases/R2023b/dsp/filter-design.html?s_tid=CRUX_topnav
و صفحهٔ designMultirateFIR در
https://UK.mathworks.com/help/dsp/ref/designmultiratefir.html
overrideها ۸ تاست: هر ۸ نام گام ۸۴۷.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ فیلتری طراحی نمی‌شود، هیچ ضریبی محاسبه
نمی‌شود، هیچ شیء مشخصات یا شیء سیستمی dsp.* ساخته
نمی‌شود و هیچ جریان‌سازی (streaming) یا سخت‌افزاری
در کار نیست و HasStreaming و HasFilterDesign صفرند.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (DelaySamples و
BandCoefficients و IntervalCoefficients و NormWeight
و ChannelCoefficients و شمارهای طول نام و رکورد از
خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۴۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء مشخصات یا ضرایب فیلتر مستند و Launched صفر
ماند و سنجاق ماند.
D2 نیمه‌بسته: fdesign میدان HasSpecObject صفرِ
صادقانه و شمار واقعیِ ورودی NumSpecs و نشاندن در
رجیستری سازگاری را دارد؛ شیء مشخصات طراحی فیلتری
ساخته نمی‌شود و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: designmethods و designopts میدان‌های
HasDesignMethod و HasDesignOptions صفرِ صادقانه و
شمار واقعیِ ورودی NumMethods و NumOptions و نشاندن
سازگاری را دارند؛ روش یا گزینهٔ واقعی‌ای برگردانده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: firceqrip و firgr میدان HasFIRFilter
صفرِ صادقانه و شمار واقعیِ ورودی NumCoefficients و
نشاندن سازگاری را دارند؛ فیلتر FIR طراحی و ضریبی
محاسبه نمی‌شود و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: designMultirateFIR میدان
HasMultirateFilter صفرِ صادقانه و شمار واقعیِ ورودی
NumStages و نشاندن سازگاری را دارد؛ فیلتر
چندنرخی‌ای طراحی نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D6 نیمه‌بسته: designLowpassFIR و designLowpassIIR
میدان HasLowpassFilter صفرِ صادقانه و شمار واقعیِ
ورودی NumCoefficients و نشاندن سازگاری را دارند؛
فیلتر پایین‌گذر FIR یا IIR طراحی و پیاده نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ توابع مستند
نوع پاسخ و مرتبه و بسامد و موج نمی‌گیرند و Launched
صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام سادهٔ مستند ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و روی داده حساب می‌شوند؛ هشت نام مستند دیگر
(iirlpnorm و designHighpassFIR و designBandpassFIR و
designBandstopFIR و designHighpassIIR و
designBandpassIIR و designBandstopIIR و filterBuilder)
و کلاس‌های dsp.* در ماندهٔ برچسب‌خورده ماندند و ساخته
نشدند و هیچ فیلتر یا شیء سیستمی یا جریان یا
سخت‌افزار واقعی‌ای شبیه‌سازی نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (designoptions فقط نام روش و شمار گزینه
می‌گیرد و گزینه‌ای برگردانده نمی‌شود؛ validstructures
فقط نام مشخصات و شمار ساختار می‌گیرد و ساختاری
برگردانده نمی‌شود؛ setspecs فقط نام مشخصات و شمار
مشخصات می‌گیرد و مشخصاتی ست نمی‌شود؛
designFracDelayFIR فقط مرتبه و تأخیر کسری می‌گیرد و
DelaySamples حاصل‌ضرب آن‌هاست و فیلتری طراحی
نمی‌شود؛ fircband فقط مرتبه و شمار باند می‌گیرد و
BandCoefficients حاصل (مرتبه+۱)×شمار باند است و
فیلتری طراحی نمی‌شود؛ fireqint فقط مرتبه و شمار
بازه می‌گیرد و IntervalCoefficients حاصل
(مرتبه+۱)×شمار بازه است و فیلتری طراحی نمی‌شود؛
firlpnorm فقط مرتبه و نرم p می‌گیرد و NormWeight
حاصل‌ضرب آن‌هاست و فیلتری طراحی نمی‌شود؛ firpr2chfb
فقط مرتبه و شمار کانال می‌گیرد و
ChannelCoefficients حاصل (مرتبه+۱)×شمار کانال است و
بانک فیلتری ساخته نمی‌شود)، تفسیر Dim1 در هر هشت
override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatModel و NumCompatSettings و TotalNumModels
و NumNameValuePairs و HasFilterDesign و HasStreaming
و HasSpecObject و NumSpecs و HasDesignMethod و
NumMethods و HasDesignOptions و NumOptions و
HasFIRFilter و NumCoefficients و HasMultirateFilter
و NumStages و HasLowpassFilter و MethodNameLength و
OptionsReturned و SpecNameLength و NumStructures و
HasValidStructures و StructuresReturned و SpecsSet و
Order و FracDelay و DelaySamples و NumBands و
BandCoefficients و NumIntervals و
IntervalCoefficients و PNorm و NormWeight و
NumChannels و ChannelCoefficients و HasFilterBank و
TotalParams نام‌های تازه. هیچ معنای ساختگی تمام‌بسته
اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "DSP System Toolbox"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no DSP System Toolbox engine is "
                 "available; no filter was designed, "
                 "no coefficients were computed, no "
                 "specification or dsp.* system object "
                 "was built and no streaming or "
                 "hardware ran")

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
        "fdesign": "fdesign",
        "designmethods": "designmethods",
        "designopts": "designopts",
        "firceqrip": "firceqrip",
        "firgr": "firgr",
        "designMultirateFIR": "designMultirateFIR",
        "designLowpassFIR": "designLowpassFIR",
        "designLowpassIIR": "designLowpassIIR",
    }
    MODE = {
        "fdesign": "Create",
        "designmethods": "Query",
        "designopts": "Query",
        "firceqrip": "Design",
        "firgr": "Design",
        "designMultirateFIR": "Design",
        "designLowpassFIR": "Design",
        "designLowpassIIR": "Design",
    }
    ENGINE = {nm: "DSPSystem" for nm in KIND}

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
                "NumNameValuePairs": sc(0),
                "HasFilterDesign": sc(0),
                "HasStreaming": sc(0)}
            if name == "fdesign":
                extra["HasSpecObject"] = sc(0)
                extra["NumSpecs"] = sc(dim1)
            elif name == "designmethods":
                extra["HasDesignMethod"] = sc(0)
                extra["NumMethods"] = sc(dim1)
            elif name == "designopts":
                extra["HasDesignOptions"] = sc(0)
                extra["NumOptions"] = sc(dim1)
            elif name in ("firceqrip", "firgr"):
                extra["HasFIRFilter"] = sc(0)
                extra["NumCoefficients"] = sc(dim1)
            elif name == "designMultirateFIR":
                extra["HasMultirateFilter"] = sc(0)
                extra["NumStages"] = sc(dim1)
            else:
                extra["HasLowpassFilter"] = sc(0)
                extra["NumCoefficients"] = sc(dim1)
            return augment(obj, extra)
        return fn

    OVERRIDE_FNS = {nm: _override(nm) for nm in KIND}

    # ---------- new plain names (D8) ----------
    def _new(name, code, kind, dim1, dim2, total, nargs,
             texts, extra_sum, specific):
        n_compat = store(dim1, dim2, "new:" + name)
        d = {
            "Type": name, "Kind": kind,
            "Engine": "DSPSystem",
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
            "HasFilterDesign": sc(0),
            "HasStreaming": sc(0),
            "Message": NO_ENGINE,
            "Simulated": sc(1)}
        d.update(specific)
        return struct(d)

    def designoptions(it, a):
        name = "designoptions"
        if len(a) != 2:
            err(name, "methodName و NumOptions لازم است")
        meth = text(name, a[0], "methodName")
        count = posint(name, a[1], "NumOptions", 0)
        return _new(
            name, 9, "DesignOptions", len(meth), count,
            len(a), len(a), [meth], 0,
            {"MethodNameLength": sc(len(meth)),
             "NumOptions": sc(count),
             "HasDesignOptions": sc(0),
             "OptionsReturned": sc(0)})

    def validstructures(it, a):
        name = "validstructures"
        if len(a) != 2:
            err(name, "specName و NumStructures "
                      "لازم است")
        spec = text(name, a[0], "specName")
        count = posint(name, a[1], "NumStructures", 0)
        return _new(
            name, 10, "ValidStructures", len(spec),
            count, len(a), len(a), [spec], 0,
            {"SpecNameLength": sc(len(spec)),
             "NumStructures": sc(count),
             "HasValidStructures": sc(0),
             "StructuresReturned": sc(0)})

    def setspecs(it, a):
        name = "setspecs"
        if len(a) != 2:
            err(name, "specName و NumSpecs لازم است")
        spec = text(name, a[0], "specName")
        count = posint(name, a[1], "NumSpecs", 0)
        return _new(
            name, 11, "SetSpecs", len(spec), count,
            len(a), len(a), [spec], 0,
            {"SpecNameLength": sc(len(spec)),
             "NumSpecs": sc(count),
             "HasSpecObject": sc(0),
             "SpecsSet": sc(0)})

    def designFracDelayFIR(it, a):
        name = "designFracDelayFIR"
        if len(a) != 2:
            err(name, "Order و FracDelay لازم است")
        order = posint(name, a[0], "Order", 1)
        delay = scalar(name, a[1], "FracDelay")
        if delay <= 0 or delay >= 1:
            err(name, "FracDelay میان صفر و یک "
                      "لازم است")
        return _new(
            name, 12, "FracDelayFIR", order, delay, 2,
            len(a), [], 0,
            {"Order": sc(order),
             "FracDelay": sc(delay),
             "DelaySamples": sc(order * delay),
             "HasFIRFilter": sc(0)})

    def fircband(it, a):
        name = "fircband"
        if len(a) != 2:
            err(name, "Order و NumBands لازم است")
        order = posint(name, a[0], "Order", 1)
        bands = posint(name, a[1], "NumBands", 1)
        return _new(
            name, 13, "Fircband", order, bands, 2,
            len(a), [], 0,
            {"Order": sc(order),
             "NumBands": sc(bands),
             "BandCoefficients": sc(
                 (order + 1) * bands),
             "HasFIRFilter": sc(0)})

    def fireqint(it, a):
        name = "fireqint"
        if len(a) != 2:
            err(name, "Order و NumIntervals لازم است")
        order = posint(name, a[0], "Order", 1)
        intervals = posint(name, a[1], "NumIntervals", 1)
        return _new(
            name, 14, "Fireqint", order, intervals, 2,
            len(a), [], 0,
            {"Order": sc(order),
             "NumIntervals": sc(intervals),
             "IntervalCoefficients": sc(
                 (order + 1) * intervals),
             "HasFIRFilter": sc(0)})

    def firlpnorm(it, a):
        name = "firlpnorm"
        if len(a) != 2:
            err(name, "Order و PNorm لازم است")
        order = posint(name, a[0], "Order", 1)
        p = scalar(name, a[1], "PNorm")
        if p < 1:
            err(name, "PNorm دست‌کم یک لازم است")
        return _new(
            name, 15, "Firlpnorm", order, p, 2,
            len(a), [], 0,
            {"Order": sc(order),
             "PNorm": sc(p),
             "NormWeight": sc(order * p),
             "HasFIRFilter": sc(0)})

    def firpr2chfb(it, a):
        name = "firpr2chfb"
        if len(a) != 2:
            err(name, "Order و NumChannels لازم است")
        order = posint(name, a[0], "Order", 1)
        channels = posint(name, a[1], "NumChannels", 1)
        return _new(
            name, 16, "Firpr2chfb", order, channels, 2,
            len(a), [], 0,
            {"Order": sc(order),
             "NumChannels": sc(channels),
             "ChannelCoefficients": sc(
                 (order + 1) * channels),
             "HasFilterBank": sc(0)})

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "designoptions": (
            designoptions,
            "designoptions\nنشاندن تحلیلی نام روش در "
            "رجیستری سازگاری؛ گزینه‌ای برگردانده "
            "نمی‌شود و Launched صفر است.\n"
            "مثال: h=designoptions('equiripple',3);"
            " s=h.MethodNameLength;", (2, 1)),
        "validstructures": (
            validstructures,
            "validstructures\nنشاندن تحلیلی نام مشخصات "
            "در رجیستری سازگاری؛ ساختاری برگردانده "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=validstructures('lowpass',2);"
            " s=h.NumStructures;", (2, 1)),
        "setspecs": (
            setspecs,
            "setspecs\nنشاندن تحلیلی نام مشخصات در "
            "رجیستری سازگاری؛ مشخصاتی ست نمی‌شود و "
            "Connected صفر است.\n"
            "مثال: h=setspecs('lowpass',2);"
            " s=h.NumSpecs;", (2, 1)),
        "designFracDelayFIR": (
            designFracDelayFIR,
            "designFracDelayFIR\nحساب تحلیلی تأخیر "
            "نمونه‌ای از مرتبه و تأخیر کسری در رجیستری "
            "سازگاری؛ فیلتری طراحی نمی‌شود و Connected "
            "صفر است.\n"
            "مثال: h=designFracDelayFIR(20,0.5);"
            " s=h.DelaySamples;", (2, 1)),
        "fircband": (
            fircband,
            "fircband\nحساب تحلیلی شمار ضرایب باندی از "
            "مرتبه و شمار باند در رجیستری سازگاری؛ "
            "فیلتری طراحی نمی‌شود و Launched صفر است.\n"
            "مثال: h=fircband(20,3);"
            " s=h.BandCoefficients;", (2, 1)),
        "fireqint": (
            fireqint,
            "fireqint\nحساب تحلیلی شمار ضرایب بازه‌ای "
            "از مرتبه و شمار بازه در رجیستری سازگاری؛ "
            "فیلتری طراحی نمی‌شود و Launched صفر است.\n"
            "مثال: h=fireqint(20,4);"
            " s=h.IntervalCoefficients;", (2, 1)),
        "firlpnorm": (
            firlpnorm,
            "firlpnorm\nحساب تحلیلی وزن نرم از مرتبه و "
            "نرم p در رجیستری سازگاری؛ فیلتری طراحی "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=firlpnorm(20,2);"
            " s=h.NormWeight;", (2, 1)),
        "firpr2chfb": (
            firpr2chfb,
            "firpr2chfb\nحساب تحلیلی شمار ضرایب کانالی "
            "از مرتبه و شمار کانال در رجیستری سازگاری؛ "
            "بانک فیلتری ساخته نمی‌شود و Connected صفر "
            "است.\n"
            "مثال: h=firpr2chfb(20,2);"
            " s=h.ChannelCoefficients;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
