# -*- coding: utf-8 -*-
"""گام ۸۲۵ — سازگاری Econometrics Toolbox (لاین ۱):
نقص‌های D1 تا D8 گام ۸۲۲ (fuzz822-fa.md). ثبت با glob
خودکار ext_compat* پس از ext_fuzz822؛ mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۸۲۲ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و Dim1
و Dim2 و TotalParams و چک‌سام و Stored و NumModels و
NumType و صفرهای Estimated و Forecasted و Simulated)
بی‌تغییر ماند و فقط رفتار واقعیِ قابل‌سنجش و
میدان‌های صادقانه افزوده شد؛ شمار آرگومان هر هشت
override نیز عین گام ۸۲۲ ماند (empiricalblm با آرگومان
دوم همچنان خطاست).
۸ نام تازهٔ مستند رسمی MathWorks از چهارده نام
ساخته‌نشدهٔ کاتالوگ گام ۸۲۲: mixsemiconjugateblm و
msVAR و lagmatrix و price2ret و ret2price و gctest و
lmctest و sampleroptions؛ غیبت هر چهارده نام پیش از
ساخت در برابر mr.BUILTINS با جمع کل ۶۴۹۷ راستی‌آزمایی
شد و جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این
فایل دقیقاً ۸ است. منابع رسمی (خوانده‌شده ۲۰۲۶-۱۲-۲۸):
https://in.mathworks.com/help/econ/msvar.html
(msVAR ترکیب mc و mdl و ویژگی‌های NumStates و
NumSeries)؛ https://uk.mathworks.com/help/econ/
sampleroptions.html (پیش‌فرض Sampler برابر Slice و
مقادیر slice و metropolis و hmc و Width مثبت و
VerbosityLevel)؛ صفحهٔ gctest در mathworks.com
(gctest(Y1,Y2) آزمون علیت گرنجر بلوکی)؛
https://au.mathworks.com/help/econ/
specification-testing-1.html (lmctest آزمون ایستایی
Leybourne-McCabe و gctest)؛ یادداشت انتشار
Econometrics در mathworks.com (lagmatrix و price2ret
و ret2price)؛ و https://au.mathworks.com/help/econ/
empiricalblm.html (BetaDraws و Sigma2Draws).
شش نام مستند دیگر در ماندهٔ برچسب‌خورده ماندند و
ساخته نشدند: tsVAR و threshold و recreg و i10test و
jcontest و fitrepanel. overrideها ۸ تاست: هر ۸ نام
گام ۸۲۲.
هیچ موفقیتی جعل نشد: Estimated و Forecasted همیشه
صفرند و هیچ پارامتری برآورد نمی‌شود، هیچ آزمونی
انجام نمی‌گردد و هیچ پیش‌بینی و نمونه‌گیری پسینی
گرفته نمی‌شود. نشاندن‌ها واقعاً در رجیستری سازگاری
این فرایند ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار تنظیم‌های سازگاری همان جفت
بُعد و TotalNumModels جمع NumModels اصلی و آن شمار)
و تبدیل‌های lagmatrix و price2ret و ret2price واقعاً
روی ورودی حساب می‌شوند (LagSum و ReturnSum و
FinalPrice از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۲۲ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و PriorKind متن
واقعی پیشین و شمارهای رجیستری سازگاری دارند؛
تک‌خروجی‌ها همچنان ساختار رجیستری‌اند نه شیء مدل
مستند با ویژگی‌های نام‌دار و Estimated صفر ماند و
سنجاق ماند.
D2 نیمه‌بسته: varm میدان‌های NumSeries و P واقعیِ
ورودی و نشاندن در رجیستری سازگاری را دارد؛ برآورد
درست‌نمایی بیشینه با estimate انجام نمی‌شود و
Estimated صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: bayesvarm و normalbvarm میدان‌های
NumSeries و P و PriorKind واقعی (Diffuse و
NormalConjugate) و نشاندن سازگاری را دارند؛
ابرپارامتر پیشین و نمونه‌گیری پسینی ندارند و
Estimated صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: سازنده‌های BLM میدان‌های
NumPredictors و BetaDim واقعیِ ورودی و PriorKind و
نشاندن سازگاری را دارند؛ ویژگی‌های پیشین Mu و V و
A و B ندارند و Estimated صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: empiricalblm میدان‌های NumBetaDraws
و NumSigma2Draws صفرِ صادقانه و نشاندن سازگاری را
دارد؛ BetaDraws و Sigma2Draws مستند گرفته نمی‌شوند
و Estimated صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: customblm میدان HasLogPDF صفرِ
صادقانه و نشاندن سازگاری را دارد و sampleroptions
مستندِ نمونه‌گیر آن ساخته شد؛ دسته‌تابع LogPDF
گرفته نمی‌شود و Estimated صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumForecasts صفرِ
صادقانه و نشاندن سازگاری را دارند؛ هیچ پیش‌بینی و
شبیه‌سازی با تابع‌های شیئی انجام نمی‌شود و
Forecasted صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام سادهٔ مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و lagmatrix و price2ret و ret2price واقعاً
روی داده حساب می‌شوند؛ شش نام مستند دیگر (tsVAR و
threshold و recreg و i10test و jcontest و
fitrepanel) در ماندهٔ برچسب‌خورده ماندند و ساخته
نشدند و هیچ برآورد واقعی‌ای انجام نمی‌شود و
Estimated و Forecasted صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (mixsemiconjugateblm با NumPredictors
برابر الگوی BLMهای گام ۸۲۲ است؛ msVAR به‌جای ترکیب
مستند msVAR(mc,mdl) سه اسکالر NumStates و NumSeries
و NumLags می‌گیرد و شیء dtmc و زیرمدل شبیه‌سازی نشد؛
lagmatrix فقط وقفهٔ اسکالر مثبت کوچک‌تر از شمار
سطرها می‌گیرد و بردار وقفه و Y0 و YF و Shape
شبیه‌سازی نشد و ماتریس وقفه‌دار برنمی‌گردد؛
price2ret فقط بردار قیمت و روش اختیاری Continuous و
Periodic و Simple می‌گیرد و TickTimes و جدول
شبیه‌سازی نشد و بردار بازده برنمی‌گردد؛ ret2price
فقط بردار بازده و StartPrice و روش اختیاری می‌گیرد
و بردار قیمت برنمی‌گردد؛ gctest فقط دو بردار هم‌طول
می‌گیرد و آزمون و p-value ندارد؛ lmctest فقط یک
بردار می‌گیرد و آزمون ندارد؛ sampleroptions فقط
جفت‌های Sampler و Width و VerbosityLevel اسکالر را
می‌گیرد و ScaleMatrix و تنظیم‌های HMC شبیه‌سازی
نشد)، و میدان‌های شبیه‌سازی Message و Kind و
PriorKind و HasCompatModel و NumCompatSettings و
TotalNumModels و NumForecasts و NumBetaDraws و
NumSigma2Draws و HasLogPDF و LagSum و DataSum و
NumNaN و ReturnSum و FirstReturn و LastReturn و
FinalPrice و CauseMean و EffectMean و SeriesMean و
Tested و HasWidth و TotalParams نام‌های تازه. هیچ
معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Econometrics Toolbox"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Econometrics Toolbox estimation "
                 "engine is available; no parameter "
                 "was estimated and no forecast "
                 "was taken")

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

    def vector(name, v, what, lo):
        try:
            arr = np.asarray(v, dtype=float)
        except (TypeError, ValueError):
            err(name, f"{what} بردار عددی لازم است")
        if (arr.ndim != 2 or min(arr.shape) != 1
                or arr.size < lo
                or not np.isfinite(arr).all()):
            err(name, f"{what} بردار متناهی دست‌کم "
                      f"{lo} عضوی لازم است")
        return arr.ravel()

    def csum(s):
        return sum(ord(c) for c in s)

    def store(dim1, dim2, setting):
        entry = REGISTRY.setdefault((dim1, dim2), {})
        entry[setting] = 1
        return len(entry)

    # ---------- overrides (D1-D8) ----------
    KIND = {
        "varm": "VAR", "bayesvarm": "BayesVAR",
        "normalbvarm": "NormalBVAR",
        "semiconjugateblm": "SemiconjugateBLM",
        "diffuseblm": "DiffuseBLM",
        "empiricalblm": "EmpiricalBLM",
        "customblm": "CustomBLM",
        "mixconjugateblm": "MixConjugateBLM",
    }
    PRIOR = {
        "varm": "MaximumLikelihood",
        "bayesvarm": "Diffuse",
        "normalbvarm": "NormalConjugate",
        "semiconjugateblm": "Semiconjugate",
        "diffuseblm": "Diffuse",
        "empiricalblm": "Empirical",
        "customblm": "Custom",
        "mixconjugateblm": "MixConjugate",
    }
    VAR_NAMES = ("varm", "bayesvarm", "normalbvarm")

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
                "PriorKind": PRIOR[name],
                "HasCompatModel": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumForecasts": sc(0)}
            if name in VAR_NAMES:
                extra["NumSeries"] = sc(dim1)
                extra["P"] = sc(dim2)
            else:
                extra["NumPredictors"] = sc(dim1)
                extra["BetaDim"] = sc(dim2)
            if name == "empiricalblm":
                extra["NumBetaDraws"] = sc(0)
                extra["NumSigma2Draws"] = sc(0)
            elif name == "customblm":
                extra["HasLogPDF"] = sc(0)
            return augment(obj, extra)
        return fn

    OVERRIDE_FNS = {nm: _override(nm) for nm in KIND}

    # ---------- new plain names (D8) ----------
    def _new(name, code, kind, dim1, dim2, total,
             nargs, texts, extra_sum, specific):
        n_compat = store(dim1, dim2, "new:" + name)
        d = {
            "Type": name, "Kind": kind,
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
            "Estimated": sc(0), "Forecasted": sc(0),
            "NumForecasts": sc(0),
            "Message": NO_ENGINE,
            "Simulated": sc(1)}
        d.update(specific)
        return struct(d)

    def mixsemiconjugateblm(it, a):
        name = "mixsemiconjugateblm"
        if len(a) != 1:
            err(name, "NumPredictors لازم است")
        dim1 = posint(name, a[0], "NumPredictors", 1)
        dim2 = dim1 + 1
        return _new(
            name, 9, "MixSemiconjugateBLM", dim1, dim2,
            dim2 + 1, 1, [], 0,
            {"NumPredictors": sc(dim1),
             "BetaDim": sc(dim2),
             "PriorKind": "MixSemiconjugate"})

    def msVAR(it, a):
        name = "msVAR"
        if len(a) != 3:
            err(name, "NumStates و NumSeries و "
                      "NumLags لازم است")
        states = posint(name, a[0], "NumStates", 2)
        series = posint(name, a[1], "NumSeries", 1)
        lags = posint(name, a[2], "NumLags", 0)
        total = states * (
            series * (series * lags + 1)
            + series * (series + 1) // 2)
        return _new(
            name, 10, "MarkovSwitchingVAR", series,
            lags, total, 3, [], states * 10000,
            {"NumStates": sc(states),
             "NumSeries": sc(series),
             "P": sc(lags)})

    def lagmatrix(it, a):
        name = "lagmatrix"
        if len(a) != 2:
            err(name, "Y و lags لازم است")
        try:
            y = np.asarray(a[0], dtype=float)
        except (TypeError, ValueError):
            err(name, "Y ماتریس عددی لازم است")
        if (y.ndim != 2 or y.shape[0] < 2
                or y.shape[1] < 1
                or not np.isfinite(y).all()):
            err(name, "Y ماتریس متناهی دست‌کم دوسطری "
                      "لازم است")
        lag = posint(name, a[1], "lags", 1)
        rows, cols = y.shape
        if lag >= rows:
            err(name, "lags کوچک‌تر از شمار سطرها "
                      "لازم است")
        return _new(
            name, 11, "LagMatrix", rows, cols,
            rows * cols, 2, [], lag * 10000,
            {"Lag": sc(lag), "NumRows": sc(rows),
             "NumCols": sc(cols),
             "NumNaN": sc(lag * cols),
             "LagSum": sc(float(y[:-lag].sum())),
             "DataSum": sc(float(y.sum()))})

    def _method(name, v):
        t = text(name, v, "Method")
        canon = {"continuous": "Continuous",
                 "periodic": "Periodic",
                 "simple": "Periodic"}.get(t.lower())
        if canon is None:
            err(name, "Method باید Continuous یا "
                      "Periodic باشد")
        return canon

    def price2ret(it, a):
        name = "price2ret"
        if not 1 <= len(a) <= 2:
            err(name, "Prices و Method اختیاری لازم "
                      "است")
        prices = vector(name, a[0], "Prices", 2)
        if (prices <= 0).any():
            err(name, "Prices مثبت لازم است")
        method = (_method(name, a[1])
                  if len(a) == 2 else "Continuous")
        if method == "Continuous":
            rets = np.log(prices[1:] / prices[:-1])
        else:
            rets = prices[1:] / prices[:-1] - 1
        n = prices.size
        return _new(
            name, 12, "PriceToReturn", n, n - 1, n - 1,
            len(a), [method], 0,
            {"Method": method,
             "MethodLength": sc(len(method)),
             "NumReturns": sc(n - 1),
             "ReturnSum": sc(float(rets.sum())),
             "FirstReturn": sc(float(rets[0])),
             "LastReturn": sc(float(rets[-1]))})

    def ret2price(it, a):
        name = "ret2price"
        if not 1 <= len(a) <= 3:
            err(name, "Returns و StartPrice و Method "
                      "اختیاری لازم است")
        rets = vector(name, a[0], "Returns", 1)
        start = (scalar(name, a[1], "StartPrice")
                 if len(a) >= 2 else 1.0)
        if start <= 0:
            err(name, "StartPrice مثبت لازم است")
        method = (_method(name, a[2])
                  if len(a) == 3 else "Continuous")
        if method == "Periodic" and (rets <= -1).any():
            err(name, "Returns بزرگ‌تر از ‎-۱ لازم "
                      "است")
        if method == "Continuous":
            final = start * float(np.exp(rets.sum()))
        else:
            final = start * float(
                np.prod(1 + rets))
        n = rets.size
        return _new(
            name, 13, "ReturnToPrice", n, n + 1, n + 1,
            len(a), [method], round(start * 100),
            {"Method": method,
             "MethodLength": sc(len(method)),
             "StartPrice": sc(start),
             "FinalPrice": sc(final),
             "NumPrices": sc(n + 1)})

    def gctest(it, a):
        name = "gctest"
        if len(a) != 2:
            err(name, "Y1 و Y2 لازم است")
        y1 = vector(name, a[0], "Y1", 3)
        y2 = vector(name, a[1], "Y2", 3)
        if y1.size != y2.size:
            err(name, "Y1 و Y2 هم‌طول لازم است")
        return _new(
            name, 14, "GrangerCausalityTest",
            y1.size, 2, 2, 2, [], 0,
            {"NumObs": sc(y1.size),
             "CauseMean": sc(float(y1.mean())),
             "EffectMean": sc(float(y2.mean())),
             "Tested": sc(0)})

    def lmctest(it, a):
        name = "lmctest"
        if len(a) != 1:
            err(name, "y لازم است")
        y = vector(name, a[0], "y", 3)
        return _new(
            name, 15, "LeybourneMcCabeTest",
            y.size, 1, 1, 1, [], 0,
            {"NumObs": sc(y.size),
             "SeriesMean": sc(float(y.mean())),
             "Tested": sc(0)})

    def sampleroptions(it, a):
        name = "sampleroptions"
        if len(a) % 2:
            err(name, "جفت‌های نام-مقدار لازم است")
        sampler = "Slice"
        width = 0.0
        has_width = 0
        verbosity = 0
        seen = set()
        for i in range(0, len(a), 2):
            key = text(name, a[i], "نام ویژگی")
            if key in seen:
                err(name, "نام ویژگی تکراری است")
            seen.add(key)
            if key == "Sampler":
                t = text(name, a[i + 1], "Sampler")
                canon = {"slice": "Slice",
                         "metropolis": "Metropolis",
                         "hmc": "HMC"}.get(t.lower())
                if canon is None:
                    err(name, "Sampler باید slice یا "
                              "metropolis یا hmc باشد")
                sampler = canon
            elif key == "Width":
                width = scalar(name, a[i + 1], "Width")
                if width <= 0:
                    err(name, "Width مثبت لازم است")
                has_width = 1
            elif key == "VerbosityLevel":
                verbosity = posint(
                    name, a[i + 1], "VerbosityLevel", 0)
            else:
                err(name, "نام ویژگی ناشناخته است")
        return _new(
            name, 16, "SamplerOptions", width,
            verbosity, len(a) // 2, len(a),
            [sampler], 0,
            {"Sampler": sampler,
             "SamplerLength": sc(len(sampler)),
             "Width": sc(width),
             "HasWidth": sc(has_width),
             "VerbosityLevel": sc(verbosity)})

    OVERRIDES = {
        "varm": (2, 1), "bayesvarm": (2, 1),
        "normalbvarm": (2, 1),
        "semiconjugateblm": (1, 1),
        "diffuseblm": (1, 1),
        "empiricalblm": (1, 1),
        "customblm": (1, 1),
        "mixconjugateblm": (1, 1),
    }
    NEW = {
        "mixsemiconjugateblm": (
            mixsemiconjugateblm,
            "mixsemiconjugateblm\nساخت تحلیلی مدل "
            "بیزی آمیختهٔ نیمه‌همیوغ در رجیستری "
            "سازگاری؛ برآوردی نیست و Estimated صفر "
            "است.\n"
            "مثال: h=mixsemiconjugateblm(3);"
            " s=h.Stored;", (1, 1)),
        "msVAR": (
            msVAR,
            "msVAR\nساخت تحلیلی مدل مارکوف-سوئیچینگ "
            "در رجیستری سازگاری؛ برآوردی نیست و "
            "Estimated صفر است.\n"
            "مثال: h=msVAR(2,3,2); s=h.Stored;",
            (3, 1)),
        "lagmatrix": (
            lagmatrix,
            "lagmatrix\nحساب تحلیلی وقفه روی داده در "
            "رجیستری سازگاری؛ ماتریس وقفه‌دار "
            "برنمی‌گردد و Estimated صفر است.\n"
            "مثال: h=lagmatrix([10;11;12;13],1);"
            " s=h.LagSum;", (2, 1)),
        "price2ret": (
            price2ret,
            "price2ret\n[RetSeries,RetTimes] = "
            "price2ret(TickSeries,TickTimes,Method) بازده "
            "عددی از قیمت (Continuous پیش‌فرض یا Periodic)؛ "
            "پیاده‌سازی عددی در ext_compat1158 است.\n"
            "مثال: s=price2ret([100;110;121],[],"
            "'Periodic');", (-1, 2)),
        "ret2price": (
            ret2price,
            "ret2price\n[TickSeries,TickTimes] = "
            "ret2price(RetSeries,StartPrice,RetTimes,Method) "
            "قیمت عددی از بازده؛ پیاده‌سازی عددی در "
            "ext_compat1158 است.\n"
            "مثال: s=ret2price([0.1;0.1],100,[],"
            "'Periodic');", (-1, 2)),
        "gctest": (
            gctest,
            "gctest\nثبت تحلیلی دو سری در رجیستری "
            "سازگاری؛ آزمونی انجام نمی‌شود و "
            "Estimated صفر است.\n"
            "مثال: h=gctest([1;2;3;4],[2;3;4;5]);"
            " s=h.NumObs;", (2, 1)),
        "lmctest": (
            lmctest,
            "lmctest\nثبت تحلیلی سری در رجیستری "
            "سازگاری؛ آزمونی انجام نمی‌شود و "
            "Estimated صفر است.\n"
            "مثال: h=lmctest([1;2;3;4]);"
            " s=h.NumObs;", (1, 1)),
        "sampleroptions": (
            sampleroptions,
            "sampleroptions\nنشاندن تحلیلی گزینه‌های "
            "نمونه‌گیر MCMC در رجیستری سازگاری؛ "
            "نمونه‌گیری انجام نمی‌شود و Estimated "
            "صفر است.\n"
            "مثال: h=sampleroptions('Sampler','hmc',"
            "'VerbosityLevel',1);"
            " s=h.VerbosityLevel;", (-1, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
