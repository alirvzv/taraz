# -*- coding: utf-8 -*-
"""گام ۸۳۳ — سازگاری Signal Integrity Toolbox (لاین ۱):
نقص‌های D1 تا D8 گام ۸۳۰ (fuzz830-fa.md). ثبت با glob
خودکار ext_compat* پس از ext_fuzz830؛ mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۸۳۰ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و Dim1
و Dim2 و TotalParams و چک‌سام و Stored و NumModels و
NumType و صفرهای Launched و Connected و Simulated)
بی‌تغییر ماند و فقط رفتار واقعیِ قابل‌سنجش و
میدان‌های صادقانه افزوده شد؛ شمار آرگومان هر هشت
override نیز عین گام ۸۳۰ ماند (دو بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks: هفت نام ماندهٔ
گام ۸۳۰ (SignalIntegrityState و
SignalIntegritySolutionSpace و bathtub و makeWave و
sndr و plotStateye و plotAveragingResults) و نام
هشتم مستند غایب openSignalIntegrityKit، چون ماندهٔ
گام ۸۳۰ فقط هفت نام داشت؛ غیبت هر هشت نام پیش از
ساخت در برابر mr.BUILTINS با جمع کل ۶۵۲۹
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است. منابع رسمی
(خوانده‌شده ۲۰۲۶-۱۲-۲۸):
https://ch.mathworks.com/help/signal-integrity/
referencelist.html (فهرست Signal Integrity Toolbox و
شرح SignalIntegrityState و
SignalIntegritySolutionSpace و bathtub و makeWave و
sndr و plotStateye و plotAveragingResults)؛
https://jp.mathworks.com/help/signal-integrity/
referencelist.html?type=function&category=
serial-link-design&s_tid=CRUX_topnav (شیء حالت و
فضای جواب برگه و منحنی bathtub)؛
https://in.mathworks.com:443/help/releases/R2026b/
signal-integrity/signal-integrity-analysis.html
(تحلیل خط فرمان: tdr و sndr و makeWave و
plotStateye و plotAveragingResults)؛ و
https://www.mathworks.com/help/signal-integrity/ref/
opensignalintegritykit.html (openSignalIntegrityKit
کیت را دانلود و استخراج و در پوشهٔ پروژه باز می‌کند
و صورت بی‌آرگومان جدول کیت‌ها را برمی‌گرداند، از
R2021b).
هشت نام مستند دیگر در ماندهٔ برچسب‌خورده ماندند و
ساخته نشدند: plotDataPattern و plotLPFR و
plotMPFR4 و plotSigmaNoise و plotVLik و
plotWaveResampled و plotInputs و validateWave؛
غیبتشان پیش از ساخت با همان جمع کل ۶۵۲۹ وارسی شد.
overrideها ۸ تاست: هر ۸ نام گام ۸۳۰.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ پروژه یا طراح پیوندی گشوده نمی‌شود، هیچ
شبیه‌سازی SPICE یا IBIS-AMI اجرا نمی‌شود، هیچ فایل
Touchstone خوانده نمی‌شود، هیچ نموداری کشیده نمی‌شود
و هیچ کیتی دانلود یا استخراج یا باز نمی‌گردد.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و bathtub و makeWave
و sndr و plotStateye و plotAveragingResults واقعاً
روی ورودی حساب می‌شوند (QFactor و BerApprox و
NumSamples و MeanLevel و SndrDb و EyeArea و
AveragedSigma از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۳۰ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء پروژه یا واسط یا برگه یا شبیه‌سازی یا موج یا
نتیجهٔ چشم و TDR مستند و Launched صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: newSignalIntegrityProject میدان
HasProject صفرِ صادقانه و نشاندن در رجیستری سازگاری
را دارد؛ پروژهٔ پیوند سریال یا موازی ساخته نمی‌شود
و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: SignalIntegrityProject و
SignalIntegrityInterface و SignalIntegritySheet
میدان‌های HasProjectObject و HasInterfaceObject و
HasSheetObject صفرِ صادقانه و نشاندن سازگاری را
دارند؛ به دادهٔ پروژهٔ واقعی وصل نیستند و Connected
صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: SignalIntegritySimulation و
SignalIntegrityWaveform میدان‌های
HasSimulationObject و HasWaveformObject صفرِ
صادقانه و نشاندن سازگاری را دارند؛ جدول نتایج و موج
واقعی ندارند و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: estimateStateye میدان‌های
NumStepResponses و NumSamples واقعیِ ورودی و
HasStatisticalEye صفرِ صادقانه و نشاندن سازگاری را
دارد؛ چشم آماری از پاسخ‌های پله ساخته نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: tdr میدان‌های NumPorts و NumSamples
واقعیِ ورودی و HasTouchstoneFile صفرِ صادقانه و
نشاندن سازگاری را دارد؛ پارامتر S یا فایل
Touchstone خوانده نمی‌شود و ناپیوستگی امپدانس مشخص
نمی‌گردد و Connected صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ سازنده‌های
مستند نام پروژه و شیء والد و گزینهٔ نام-مقدار
نمی‌گیرند و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام سادهٔ مستند ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و bathtub و makeWave و sndr و plotStateye و
plotAveragingResults واقعاً روی داده حساب می‌شوند؛
هشت نام مستند دیگر (plotDataPattern و plotLPFR و
plotMPFR4 و plotSigmaNoise و plotVLik و
plotWaveResampled و plotInputs و validateWave) در
ماندهٔ برچسب‌خورده ماندند و ساخته نشدند و هیچ
شبیه‌سازی واقعی‌ای انجام نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (SignalIntegrityState و
SignalIntegritySolutionSpace فقط نام برگه و شمار
اختیاری می‌گیرند و شیء والد نمی‌گیرند؛ bathtub فقط
Sigma و Margin اسکالر می‌گیرد و BerApprox تقریب
تحلیلی گاوسی 0.5*erfc(Q/sqrt(2)) است نه منحنی
مستند؛ makeWave فقط الگوی رشته‌ای ‎'0' و ‎'1' و
SamplesPerSymbol اختیاری می‌گیرد و موج برنمی‌گردد؛
sndr فقط توان سیگنال و توان نویز و اعوجاج می‌گیرد و
SndrDb ده برابر لگاریتم دهدهی نسبت آن‌هاست و شیء
مستند برنمی‌گردد؛ plotStateye فقط EyeHeight و
EyeWidth می‌گیرد و EyeArea حاصل‌ضرب آن‌هاست و
نموداری نیست؛ plotAveragingResults فقط
NumAverages و Sigma می‌گیرد و AveragedSigma برابر
Sigma/sqrt(NumAverages) است و نموداری نیست؛
openSignalIntegrityKit فقط نام کیت و پوشهٔ اختیاری
می‌گیرد و صورت بی‌آرگومان جدول کیت‌ها شبیه‌سازی
نشد و دانلود و استخراج و گشودنی نیست)، تفسیر
Dim1 و Dim2 در estimateStateye و tdr به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و
Kind و Mode و Engine و HasCompatModel و
NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasProject و HasProjectObject و
HasInterfaceObject و HasSheetObject و
HasSimulationObject و HasWaveformObject و
NumStepResponses و NumSamples و HasStatisticalEye و
NumPorts و HasTouchstoneFile و SheetNameLength و
StateIndex و HasStateObject و NumSolutions و
HasSolutionSpaceObject و Sigma و Margin و QFactor و
BerApprox و Plotted و NumSymbols و
SamplesPerSymbol و MeanLevel و HasWaveform و
SignalPower و NoiseDistortionPower و PowerRatio و
SndrDb و HasSndrObject و EyeHeight و EyeWidth و
EyeArea و AspectRatio و NumAverages و
AveragedSigma و VarianceReduction و KitNameLength و
FolderLength و Downloaded و Extracted و Opened و
TotalParams نام‌های تازه. هیچ معنای ساختگی
تمام‌بسته اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت
نیمه‌بسته‌اند.
"""


def register(H):
    import math

    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Signal Integrity Toolbox"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Signal Integrity Toolbox engine "
                 "is available; no project was opened, "
                 "no simulation was run and no "
                 "connection was made")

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

    def posint(name, v, what, lo, hi=None):
        x = scalar(name, v, what)
        if x != int(x) or x < lo or (
                hi is not None and x > hi):
            err(name, f"{what} عدد صحیح دست‌کم {lo} "
                      "لازم است")
        return int(x)

    def positive(name, v, what, allow_zero=False):
        x = scalar(name, v, what)
        if x < 0 or (x == 0 and not allow_zero):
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
        "newSignalIntegrityProject": "LinkProject",
        "SignalIntegrityProject": "ProjectObject",
        "SignalIntegrityInterface": "InterfaceObject",
        "SignalIntegritySheet": "SheetObject",
        "SignalIntegritySimulation": "SimulationObject",
        "SignalIntegrityWaveform": "WaveformObject",
        "estimateStateye": "StatisticalEye",
        "tdr": "TimeDomainReflectometry",
    }
    MODE = {
        "newSignalIntegrityProject": "Create",
        "SignalIntegrityProject": "Object",
        "SignalIntegrityInterface": "Object",
        "SignalIntegritySheet": "Object",
        "SignalIntegritySimulation": "Object",
        "SignalIntegrityWaveform": "Object",
        "estimateStateye": "Estimate",
        "tdr": "Characterize",
    }
    ENGINE = {nm: "SignalIntegrityToolbox"
              for nm in KIND}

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
            if name == "newSignalIntegrityProject":
                extra["HasProject"] = sc(0)
            elif name == "SignalIntegrityProject":
                extra["HasProjectObject"] = sc(0)
            elif name == "SignalIntegrityInterface":
                extra["HasInterfaceObject"] = sc(0)
            elif name == "SignalIntegritySheet":
                extra["HasSheetObject"] = sc(0)
            elif name == "SignalIntegritySimulation":
                extra["HasSimulationObject"] = sc(0)
            elif name == "SignalIntegrityWaveform":
                extra["HasWaveformObject"] = sc(0)
            elif name == "estimateStateye":
                extra["NumStepResponses"] = sc(dim1)
                extra["NumSamples"] = sc(dim2)
                extra["HasStatisticalEye"] = sc(0)
            elif name == "tdr":
                extra["NumPorts"] = sc(dim1)
                extra["NumSamples"] = sc(dim2)
                extra["HasTouchstoneFile"] = sc(0)
            return augment(obj, extra)
        return fn

    OVERRIDE_FNS = {nm: _override(nm) for nm in KIND}

    # ---------- new plain names (D8) ----------
    def _new(name, code, kind, dim1, dim2, total, nargs,
             texts, extra_sum, specific):
        n_compat = store(dim1, dim2, "new:" + name)
        d = {
            "Type": name, "Kind": kind,
            "Engine": "SignalIntegrityToolbox",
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

    def _sheet_object(name, code, kind, flag):
        def fn(it, a):
            if not 1 <= len(a) <= 2:
                err(name, "sheet و شمار اختیاری لازم است")
            sheet = text(name, a[0], "sheet")
            count = (posint(name, a[1], "Count", 0)
                     if len(a) == 2 else 1)
            specific = {"SheetNameLength": sc(len(sheet)),
                        flag: sc(0)}
            if name == "SignalIntegrityState":
                specific["StateIndex"] = sc(count)
            else:
                specific["NumSolutions"] = sc(count)
            return _new(name, code, kind, len(sheet),
                        count, len(a), len(a), [sheet],
                        0, specific)
        return fn

    def bathtub(it, a):
        name = "bathtub"
        if len(a) != 2:
            err(name, "Sigma و Margin لازم است")
        sigma = positive(name, a[0], "Sigma")
        margin = positive(name, a[1], "Margin",
                          allow_zero=True)
        q = margin / sigma
        ber = 0.5 * math.erfc(q / math.sqrt(2.0))
        return _new(
            name, 11, "BathtubCurve", sigma, margin, 2,
            len(a), [], 0,
            {"Sigma": sc(sigma), "Margin": sc(margin),
             "QFactor": sc(q), "BerApprox": sc(ber),
             "Plotted": sc(0)})

    def makeWave(it, a):
        name = "makeWave"
        if not 1 <= len(a) <= 2:
            err(name, "pattern و SamplesPerSymbol "
                      "اختیاری لازم است")
        pattern = text(name, a[0], "pattern")
        if len(pattern) > 4096 or any(
                c not in "01" for c in pattern):
            err(name, "pattern رشتهٔ ‎'0' و ‎'1' لازم است")
        sps = (posint(name, a[1], "SamplesPerSymbol",
                      1, 1024)
               if len(a) == 2 else 1)
        ones = pattern.count("1")
        return _new(
            name, 12, "SymbolPatternWaveform",
            len(pattern), sps, len(pattern) * sps,
            len(a), [pattern], ones,
            {"NumSymbols": sc(len(pattern)),
             "SamplesPerSymbol": sc(sps),
             "NumSamples": sc(len(pattern) * sps),
             "MeanLevel": sc(ones / len(pattern)),
             "HasWaveform": sc(0)})

    def sndr(it, a):
        name = "sndr"
        if len(a) != 2:
            err(name, "SignalPower و "
                      "NoiseDistortionPower لازم است")
        signal = positive(name, a[0], "SignalPower")
        noise = positive(name, a[1],
                         "NoiseDistortionPower")
        ratio = signal / noise
        return _new(
            name, 13, "SndrObject", signal, noise, 2,
            len(a), [], 0,
            {"SignalPower": sc(signal),
             "NoiseDistortionPower": sc(noise),
             "PowerRatio": sc(ratio),
             "SndrDb": sc(10.0 * math.log10(ratio)),
             "HasSndrObject": sc(0)})

    def plotStateye(it, a):
        name = "plotStateye"
        if len(a) != 2:
            err(name, "EyeHeight و EyeWidth لازم است")
        height = positive(name, a[0], "EyeHeight")
        width = positive(name, a[1], "EyeWidth")
        return _new(
            name, 14, "StatisticalEyePlot", height,
            width, 2, len(a), [], 0,
            {"EyeHeight": sc(height),
             "EyeWidth": sc(width),
             "EyeArea": sc(height * width),
             "AspectRatio": sc(width / height),
             "Plotted": sc(0)})

    def plotAveragingResults(it, a):
        name = "plotAveragingResults"
        if len(a) != 2:
            err(name, "NumAverages و Sigma لازم است")
        count = posint(name, a[0], "NumAverages", 1)
        sigma = positive(name, a[1], "Sigma")
        return _new(
            name, 15, "AveragingResultsPlot", count,
            sigma, 2, len(a), [], 0,
            {"NumAverages": sc(count),
             "Sigma": sc(sigma),
             "AveragedSigma": sc(
                 sigma / math.sqrt(count)),
             "VarianceReduction": sc(count),
             "Plotted": sc(0)})

    def openSignalIntegrityKit(it, a):
        name = "openSignalIntegrityKit"
        if not 1 <= len(a) <= 2:
            err(name, "kitName و projectFolder اختیاری "
                      "لازم است")
        kit = text(name, a[0], "kitName")
        folder = (text(name, a[1], "projectFolder")
                  if len(a) == 2 else "")
        texts = [kit, folder] if folder else [kit]
        return _new(
            name, 16, "SignalIntegrityKit", len(kit),
            len(folder), len(a), len(a), texts, 0,
            {"KitNameLength": sc(len(kit)),
             "FolderLength": sc(len(folder)),
             "Downloaded": sc(0), "Extracted": sc(0),
             "Opened": sc(0)})

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "SignalIntegrityState": (
            _sheet_object("SignalIntegrityState", 9,
                          "StateObject",
                          "HasStateObject"),
            "SignalIntegrityState\nنشاندن تحلیلی شیء حالت "
            "برگه در رجیستری سازگاری؛ شیء حالتی نیست و "
            "Connected صفر است.\n"
            "مثال: h=SignalIntegrityState('sheet1',2);"
            " s=h.SheetNameLength;", (-1, 1)),
        "SignalIntegritySolutionSpace": (
            _sheet_object(
                "SignalIntegritySolutionSpace", 10,
                "SolutionSpaceObject",
                "HasSolutionSpaceObject"),
            "SignalIntegritySolutionSpace\nنشاندن تحلیلی "
            "فضای جواب برگه در رجیستری سازگاری؛ فضای "
            "جوابی نیست و Connected صفر است.\n"
            "مثال: h=SignalIntegritySolutionSpace("
            "'sheet1',8); s=h.NumSolutions;", (-1, 1)),
        "bathtub": (
            bathtub,
            "bathtub\nحساب تحلیلی تقریب گاوسی BER از "
            "Sigma و Margin در رجیستری سازگاری؛ منحنی "
            "کشیده نمی‌شود و Plotted صفر است.\n"
            "مثال: h=bathtub(0.1,0.7); s=h.QFactor;",
            (2, 1)),
        "makeWave": (
            makeWave,
            "makeWave\nحساب تحلیلی الگوی نماد در رجیستری "
            "سازگاری؛ موجی برنمی‌گردد و HasWaveform صفر "
            "است.\n"
            "مثال: h=makeWave('10110',4);"
            " s=h.NumSamples;", (-1, 1)),
        "sndr": (
            sndr,
            "sndr\nحساب تحلیلی نسبت سیگنال به نویز و "
            "اعوجاج در رجیستری سازگاری؛ شیء مستند "
            "برنمی‌گردد و Connected صفر است.\n"
            "مثال: h=sndr(100,1); s=h.SndrDb;", (2, 1)),
        "plotStateye": (
            plotStateye,
            "plotStateye\nحساب تحلیلی مساحت چشم آماری در "
            "رجیستری سازگاری؛ نموداری کشیده نمی‌شود و "
            "Plotted صفر است.\n"
            "مثال: h=plotStateye(0.8,0.6);"
            " s=h.EyeArea;", (2, 1)),
        "plotAveragingResults": (
            plotAveragingResults,
            "plotAveragingResults\nحساب تحلیلی میانگین‌گیری "
            "در رجیستری سازگاری؛ نموداری کشیده نمی‌شود و "
            "Plotted صفر است.\n"
            "مثال: h=plotAveragingResults(16,0.4);"
            " s=h.AveragedSigma;", (2, 1)),
        "openSignalIntegrityKit": (
            openSignalIntegrityKit,
            "openSignalIntegrityKit\nنشاندن تحلیلی نام کیت "
            "در رجیستری سازگاری؛ دانلود و استخراج و "
            "گشودنی نیست و Launched صفر است.\n"
            "مثال: h=openSignalIntegrityKit("
            "'PCIe_Gen5_NVMe','proj');"
            " s=h.KitNameLength;", (-1, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
