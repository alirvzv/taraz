# -*- coding: utf-8 -*-
"""گام ۸۹۰ — سازگاری Phased Array System Toolbox
(لاین ۱): نقص‌های D1 تا D8 گام ۸۸۷ (fuzz887-fa.md). ثبت
با glob خودکار ext_compat* پس از ext_fuzz887؛ mr.py دست
نخورد و وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ
استاندارد پایتون و numpy موجود). سبد فازینگ گام ۸۸۷
عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و شمار
آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و Stored
و NumModels و NumType و صفرهای Launched و Connected
و Simulated) بی‌تغییر ماند و فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۸۸۷ ماند (دو
بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از ماندهٔ هشت‌نامی
گام ۸۸۷: stokes و rotpat و polellip و polratio و
polloss و polsignature و local2globalcoord و
global2localcoord؛ غیبت هر هشت نام پیش از ساخت در
برابر mr.BUILTINS با جمع کل ۶۷۵۶ راستی‌آزمایی شد و
جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است و از ماندهٔ گام ۸۸۷ نامی نماند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(ردهٔ آنتن و میکروفون و مبدل سونار و صفحهٔ stokes و
local2globalcoord در fuzz887-fa.md ثبت است):
stokes پارامترهای استوکس موج قطبیده را می‌دهد؛
rotpat الگوی تابش را می‌چرخاند؛ polellip پارامترهای
بیضی قطبش را می‌دهد؛ polratio نسبت قطبش را می‌دهد؛
polloss تلفات قطبش را می‌دهد؛ polsignature امضای
قطبش را می‌دهد؛ local2globalcoord مختصات محلی را به
سراسری می‌برد؛ و global2localcoord مختصات سراسری را
به محلی می‌برد.
overrideها ۸ تاست: هر ۸ نام گام ۸۸۷.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ سیگنال یا الگوی تابش یا میدان قطبیده‌ای
پردازش نمی‌شود، هیچ تابع ابهام یا بردار هدایت
داپلری محاسبه نمی‌شود، هیچ الگویی تبدیل یا چرخانده
نمی‌شود، هیچ پارامتر استوکس یا بیضی یا نسبت یا
تلفات یا امضای قطبشی محاسبه نمی‌شود و هیچ مختصاتی
تبدیل نمی‌شود و HasArrayProcessing صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام آرایه و
رکورد از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۸۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه اندازهٔ تابع ابهام یا الگوی تابش یا بردار هدایت
مستند و Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: ambgfun و pambgfun میدان
HasAmbiguityFunction و HasPeriodicAmbiguityFunction
صفرِ صادقانه و شمار واقعیِ ورودی
NumAmbiguityFunctions و
NumPeriodicAmbiguityFunctions و نشاندن سازگاری را
دارند؛ تابع ابهامی محاسبه نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D3 نیمه‌بسته: azel2uvpat و uv2azelpat میدان
HasAzElToUvPattern و HasUvToAzElPattern صفرِ
صادقانه و شمار واقعیِ ورودی NumAzElToUvPatterns و
NumUvToAzElPatterns و نشاندن سازگاری را دارند؛
الگوی تابشی تبدیل نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D4 نیمه‌بسته: azelcut2pat میدان HasAzElCutPattern
صفرِ صادقانه و شمار واقعیِ ورودی
NumAzElCutPatterns و نشاندن سازگاری را دارد؛ الگوی
سه‌بعدی از برش‌ها ساخته نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D5 نیمه‌بسته: circpol2pol و pol2circpol میدان
HasCircularToLinearPolarization و
HasLinearToCircularPolarization صفرِ صادقانه و شمار
واقعیِ ورودی NumCircularToLinearPolarizations و
NumLinearToCircularPolarizations و نشاندن سازگاری
را دارند؛ نمایش میدان قطبیده‌ای تبدیل نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: dopsteeringvec میدان
HasDopplerSteeringVector صفرِ صادقانه و شمار
واقعیِ ورودی NumDopplerSteeringVectors و نشاندن
سازگاری را دارد؛ بردار هدایت داپلری محاسبه نمی‌شود
و Connected صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ سیگنال یا
الگوی تابش یا میدان مستند را نمی‌گیرند و Launched
صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هر هشت نام مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ از ماندهٔ گام
۸۸۷ نامی نماند و هیچ پردازش آرایه‌ای واقعی‌ای
شبیه‌سازی نمی‌شود و Launched و Connected صفر
ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام آرایه و شمار رکورد
می‌گیرند؛ پارامتر استوکسی محاسبه نمی‌شود و الگویی
چرخانده نمی‌شود و بیضی و نسبت و تلفات و امضای
قطبشی محاسبه نمی‌شود و مختصاتی تبدیل نمی‌شود)،
تفسیر Dim1 در هر هشت override به‌صورت شمارهای
ورودی، و میدان‌های شبیه‌سازی Message و Kind و Mode
و Engine و HasCompatModel و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasArrayProcessing و HasAmbiguityFunction و
NumAmbiguityFunctions و HasPeriodicAmbiguityFunction
و NumPeriodicAmbiguityFunctions و
HasAzElToUvPattern و NumAzElToUvPatterns و
HasUvToAzElPattern و NumUvToAzElPatterns و
HasAzElCutPattern و NumAzElCutPatterns و
HasCircularToLinearPolarization و
NumCircularToLinearPolarizations و
HasLinearToCircularPolarization و
NumLinearToCircularPolarizations و
HasDopplerSteeringVector و
NumDopplerSteeringVectors و ArrayNameLength و
NumStokesVectors و HasStokesVector و
StokesVectorsComputed و NumRotatedPatterns و
HasRotatedPattern و PatternsRotated و
NumPolarizationEllipses و HasPolarizationEllipse و
PolarizationEllipsesComputed و
NumPolarizationRatios و HasPolarizationRatio و
PolarizationRatiosComputed و NumPolarizationLosses
و HasPolarizationLoss و PolarizationLossesComputed
و NumPolarizationSignatures و
HasPolarizationSignature و
PolarizationSignaturesComputed و
NumLocalToGlobalCoords و HasLocalToGlobalCoord و
LocalToGlobalCoordsConverted و
NumGlobalToLocalCoords و HasGlobalToLocalCoord و
GlobalToLocalCoordsConverted و TotalParams نام‌های
تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Phased Array System Toolbox"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Phased Array engine is "
                 "available; no signal, radiation "
                 "pattern or polarized field was "
                 "processed, no ambiguity function "
                 "or Doppler steering vector was "
                 "computed, no pattern was "
                 "converted or rotated, no Stokes "
                 "parameter, polarization ellipse, "
                 "ratio, loss or signature was "
                 "computed and no coordinate was "
                 "converted")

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
        "ambgfun": "ambgfun",
        "pambgfun": "pambgfun",
        "azel2uvpat": "azel2uvpat",
        "uv2azelpat": "uv2azelpat",
        "azelcut2pat": "azelcut2pat",
        "circpol2pol": "circpol2pol",
        "pol2circpol": "pol2circpol",
        "dopsteeringvec": "dopsteeringvec",
    }
    MODE = {
        "ambgfun": "Ambiguity",
        "pambgfun": "Ambiguity",
        "azel2uvpat": "Pattern",
        "uv2azelpat": "Pattern",
        "azelcut2pat": "Pattern",
        "circpol2pol": "Polarization",
        "pol2circpol": "Polarization",
        "dopsteeringvec": "Steering",
    }
    ENGINE = {nm: "PHASEDARRAY" for nm in KIND}
    SPECIFIC = {
        "ambgfun": ("HasAmbiguityFunction",
                    "NumAmbiguityFunctions"),
        "pambgfun": ("HasPeriodicAmbiguityFunction",
                     "NumPeriodicAmbiguityFunctions"),
        "azel2uvpat": ("HasAzElToUvPattern",
                       "NumAzElToUvPatterns"),
        "uv2azelpat": ("HasUvToAzElPattern",
                       "NumUvToAzElPatterns"),
        "azelcut2pat": ("HasAzElCutPattern",
                        "NumAzElCutPatterns"),
        "circpol2pol": (
            "HasCircularToLinearPolarization",
            "NumCircularToLinearPolarizations"),
        "pol2circpol": (
            "HasLinearToCircularPolarization",
            "NumLinearToCircularPolarizations"),
        "dopsteeringvec": (
            "HasDopplerSteeringVector",
            "NumDopplerSteeringVectors"),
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
                "HasCompatModel": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasArrayProcessing": sc(0),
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
            "Engine": "PHASEDARRAY",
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
            "HasArrayProcessing": sc(0),
            "Message": NO_ENGINE,
            "Simulated": sc(1)}
        d.update(specific)
        return struct(d)

    def _prop(name, code, num_f, has_f, done_f):
        def fn(it, a):
            if len(a) != 2:
                err(name, f"arrayName و {num_f} لازم است")
            array = text(name, a[0], "arrayName")
            count = posint(name, a[1], num_f, 0)
            return _new(
                name, code, name, len(array), count,
                len(a), len(a), [array], 0,
                {"ArrayNameLength": sc(len(array)),
                 num_f: sc(count),
                 has_f: sc(0),
                 done_f: sc(0)})
        return fn

    stokes = _prop(
        "stokes", 9, "NumStokesVectors",
        "HasStokesVector", "StokesVectorsComputed")
    rotpat = _prop(
        "rotpat", 10, "NumRotatedPatterns",
        "HasRotatedPattern", "PatternsRotated")
    polellip = _prop(
        "polellip", 11, "NumPolarizationEllipses",
        "HasPolarizationEllipse",
        "PolarizationEllipsesComputed")
    polratio = _prop(
        "polratio", 12, "NumPolarizationRatios",
        "HasPolarizationRatio",
        "PolarizationRatiosComputed")
    polloss = _prop(
        "polloss", 13, "NumPolarizationLosses",
        "HasPolarizationLoss",
        "PolarizationLossesComputed")
    polsignature = _prop(
        "polsignature", 14,
        "NumPolarizationSignatures",
        "HasPolarizationSignature",
        "PolarizationSignaturesComputed")
    local2globalcoord = _prop(
        "local2globalcoord", 15,
        "NumLocalToGlobalCoords",
        "HasLocalToGlobalCoord",
        "LocalToGlobalCoordsConverted")
    global2localcoord = _prop(
        "global2localcoord", 16,
        "NumGlobalToLocalCoords",
        "HasGlobalToLocalCoord",
        "GlobalToLocalCoordsConverted")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "stokes": (
            stokes,
            "stokes\nنشاندن تحلیلی نام آرایه در رجیستری سازگاری؛ پارامتر استوکسی محاسبه نمی‌شود و Connected صفر است.\n"
            "مثال: h=stokes('pat890a',2);"
            " s=h.NumStokesVectors;", (2, 1)),
        "rotpat": (
            rotpat,
            "rotpat\nنشاندن تحلیلی نام آرایه در رجیستری سازگاری؛ الگویی چرخانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=rotpat('pat890bb',2);"
            " s=h.NumRotatedPatterns;", (2, 1)),
        "polellip": (
            polellip,
            "polellip\nنشاندن تحلیلی نام آرایه در رجیستری سازگاری؛ بیضی قطبشی محاسبه نمی‌شود و Connected صفر است.\n"
            "مثال: h=polellip('pat890ccc',2);"
            " s=h.NumPolarizationEllipses;", (2, 1)),
        "polratio": (
            polratio,
            "polratio\nنشاندن تحلیلی نام آرایه در رجیستری سازگاری؛ نسبت قطبشی محاسبه نمی‌شود و Connected صفر است.\n"
            "مثال: h=polratio('pat890dddd',2);"
            " s=h.NumPolarizationRatios;", (2, 1)),
        "polloss": (
            polloss,
            "polloss\nنشاندن تحلیلی نام آرایه در رجیستری سازگاری؛ تلفات قطبشی محاسبه نمی‌شود و Connected صفر است.\n"
            "مثال: h=polloss('pat890eeeee',2);"
            " s=h.NumPolarizationLosses;", (2, 1)),
        "polsignature": (
            polsignature,
            "polsignature\nنشاندن تحلیلی نام آرایه در رجیستری سازگاری؛ امضای قطبشی محاسبه نمی‌شود و Connected صفر است.\n"
            "مثال: h=polsignature('pat890ffffff',2);"
            " s=h.NumPolarizationSignatures;", (2, 1)),
        "local2globalcoord": (
            local2globalcoord,
            "local2globalcoord\nنشاندن تحلیلی نام آرایه در رجیستری سازگاری؛ مختصاتی تبدیل نمی‌شود و Connected صفر است.\n"
            "مثال: h=local2globalcoord('pat890ggggggg',2);"
            " s=h.NumLocalToGlobalCoords;", (2, 1)),
        "global2localcoord": (
            global2localcoord,
            "global2localcoord\nنشاندن تحلیلی نام آرایه در رجیستری سازگاری؛ مختصاتی تبدیل نمی‌شود و Connected صفر است.\n"
            "مثال: h=global2localcoord('pat890hhhhhhhh',2);"
            " s=h.NumGlobalToLocalCoords;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
