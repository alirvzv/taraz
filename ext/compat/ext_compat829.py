# -*- coding: utf-8 -*-
"""گام ۸۲۹ — سازگاری HDL Verifier (لاین ۱):
نقص‌های D1 تا D8 گام ۸۲۶ (fuzz826-fa.md). ثبت با glob
خودکار ext_compat* پس از ext_fuzz826؛ mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۸۲۶ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و Dim1
و Dim2 و TotalParams و چک‌سام و Stored و NumModels و
NumType و صفرهای Launched و Connected و Simulated)
بی‌تغییر ماند و فقط رفتار واقعیِ قابل‌سنجش و
میدان‌های صادقانه افزوده شد؛ شمار آرگومان هر هشت
override نیز عین گام ۸۲۶ ماند (دو بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از شانزده نام
ساخته‌نشدهٔ کاتالوگ گام ۸۲۶: mvl2dec و
notifyMatlabServer و hdlsimmatlab و
hdlsimmatlabsysobj و matlabcp و matlabtb و vsimmatlab
و vsimmatlabsysobj؛ غیبت هر شانزده نام پیش از ساخت در
برابر mr.BUILTINS با جمع کل ۶۵۱۳ راستی‌آزمایی شد و
جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است. منابع رسمی (خوانده‌شده ۲۰۲۶-۱۲-۲۸):
https://www.mathworks.com/help/releases/R2023a/
hdlverifier/matlab-cosimulation.html?s_tid=CRUX_lftnav
(فهرست MATLAB Cosimulation و شرح hdlsimmatlab و
hdlsimmatlabsysobj و vsimmatlab و vsimmatlabsysobj و
matlabcp و matlabtb و notifyMatlabServer)؛
https://in.mathworks.com/help/hdlverifier/
referencelist.html?type=function&category=
algorithm-verification&s_tid=CRUX_topnav (شرح
notifyMatlabServer: فرستادن شناسهٔ رویداد و شناسهٔ
فرایند شبیه‌ساز HDL به سرور MATLAB؛ matlabcp پیوند
تابع مؤلفهٔ MATLAB با طرح HDL نمونه‌سازی‌شده؛
matlabtb زمان‌بندی نشست تست‌بنچ MATLAB)؛
https://www.mathworks.com/help/hdlverifier/ug/
set-up-matlab-hdl-simulator-connection.html (بارگذاری
نمونه با vsimmatlab یا hdlsimmatlab و اتصال با
matlabtb یا matlabcp)؛
https://ch.mathworks.com/help/hdlverifier/ref/
vsimmatlab.html (vsimmatlab instance در ModelSim، نه
MATLAB، نمونه را بارگذاری و پیوند را برپا می‌کند)؛
http://in.mathworks.com/help/hdlverifier/ref/
vsimmatlabsysobj.html (همان برای شیء System و گزینهٔ
‎-socket)؛ و https://www.mathworks.com/help/releases/
R2023a/hdlverifier/ug/data-type-conversions.html
(mvl2dec بردار منطقی را به دهدهی بی‌علامت بدل می‌کند
و mvl2dec(val,true) صورت علامت‌دار است و فقط نویسه‌های
‎'0' و ‎'1' تبدیل‌پذیرند).
هشت نام مستند دیگر در ماندهٔ برچسب‌خورده ماندند و
ساخته نشدند: breakHdlSim و cosimulationConfiguration
و hdlsimulink و tclHdlSim و vsimulink و
filProgramFPGA و cosimWizard و filWizard.
overrideها ۸ تاست: هر ۸ نام گام ۸۲۶.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ شبیه‌ساز HDL آغاز نمی‌شود، هیچ سروری
برپا و هیچ اتصال و بارگذاری و زمان‌بندی‌ای انجام
نمی‌گردد. نشاندن‌ها واقعاً در رجیستری سازگاری این
فرایند ذخیره می‌شوند (Stored یک و NumCompatSettings
شمار تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و mvl2dec و dec2mvl
واقعاً روی ورودی حساب می‌شوند (DecimalValue و
TruncatedValue و BitCount از خود داده)، با Simulated
یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۲۶ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Simulator متن واقعی شبیه‌ساز و شمارهای
رجیستری سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار
رجیستری‌اند نه شیء System یا دستهٔ آغاز یا بردار
نویسه‌ای مستند و Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: hdlcosim میدان HasSystemObject صفرِ
صادقانه و نشاندن در رجیستری سازگاری را دارد؛ شیء
HDLCosimulation با ویژگی‌های نام‌دار ساخته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: vsim و nclaunch و launchVCS میدان
Simulator واقعی (ModelSim و Xcelium و VCS) و
HasSimulatorProcess صفرِ صادقانه و نشاندن سازگاری را
دارند؛ هیچ شبیه‌سازی آغاز نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D4 نیمه‌بسته: hdldaemon میدان HasServer صفرِ
صادقانه و نشاندن سازگاری را دارد؛ سرور MATLAB روی
حافظهٔ مشترک یا سوکت برپا نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D5 نیمه‌بسته: pingHdlSim و waitForHdlClient میدان‌های
Timeout و EventID واقعیِ ورودی و Blocked صفرِ
صادقانه و نشاندن سازگاری را دارند؛ بر رویداد
شبیه‌ساز زنده نگه نمی‌دارند و Connected صفر ماند و
سنجاق ماند.
D6 نیمه‌بسته: dec2mvl میدان‌های Value و Width واقعی
و TruncatedValue و BitCount حساب‌شده از خود ورودی و
نشاندن سازگاری را دارد و mvl2dec مستندِ وارون آن
ساخته شد و واقعاً حساب می‌کند؛ بردار نویسه‌ای
دودویی برنمی‌گردد و Connected صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs صفرِ
صادقانه و نشاندن سازگاری را دارند؛ آغازگرهای مستند
گزینهٔ رشته‌ای و نام-مقدار نمی‌گیرند و Launched صفر
ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام سادهٔ مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و mvl2dec واقعاً روی داده حساب می‌شود؛ هشت نام
مستند دیگر (breakHdlSim و cosimulationConfiguration
و hdlsimulink و tclHdlSim و vsimulink و
filProgramFPGA و cosimWizard و filWizard) در ماندهٔ
برچسب‌خورده ماندند و ساخته نشدند و هیچ هم‌شبیه‌سازی
واقعی‌ای انجام نمی‌شود و Launched و Connected صفر
ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (mvl2dec فقط رشتهٔ ‎'0' و ‎'1' و پرچم
علامت اسکالر اختیاری می‌گیرد و عدد دهدهی برنمی‌گردد
بلکه در DecimalValue می‌نشیند؛ notifyMatlabServer
فقط eventID و پورت اختیاری می‌گیرد و در شبیه‌ساز
اجرا نمی‌شود و چیزی فرستاده نمی‌گردد؛
hdlsimmatlab و hdlsimmatlabsysobj و matlabcp و
matlabtb و vsimmatlab و vsimmatlabsysobj فقط نام
نمونه و پورت اختیاری می‌گیرند و آرگومان‌های خط فرمان
شبیه‌ساز و گزینه‌های ‎-socket و ‎-mfunc و ‎-repeat
شبیه‌سازی نشد و هیچ بارگذاری و پیوند و زمان‌بندی‌ای
نیست)، و میدان‌های شبیه‌سازی Message و Kind و Mode
و Simulator و HasCompatModel و NumCompatSettings و
TotalNumModels و NumNameValuePairs و HasSystemObject
و HasSimulatorProcess و HasServer و Timeout و
EventID و Blocked و Value و Width و TruncatedValue
و BitCount و NumBits و Signed و DecimalValue و
UnsignedValue و Port و Sent و InstanceLength و
Loaded و Associated و Scheduled و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "HDL Verifier"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no HDL Verifier cosimulation engine "
                 "is available; no HDL simulator was "
                 "launched and no connection was made")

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

    def csum(s):
        return sum(ord(c) for c in s)

    def store(dim1, dim2, setting):
        entry = REGISTRY.setdefault((dim1, dim2), {})
        entry[setting] = 1
        return len(entry)

    # ---------- overrides (D1-D8) ----------
    KIND = {
        "hdlcosim": "HDLCosimulation",
        "vsim": "ModelSimLaunch",
        "nclaunch": "XceliumLaunch",
        "launchVCS": "VCSLaunch",
        "hdldaemon": "MATLABServer",
        "pingHdlSim": "PingHdlSim",
        "waitForHdlClient": "WaitForHdlClient",
        "dec2mvl": "DecimalToMVL",
    }
    MODE = {
        "hdlcosim": "SystemObject",
        "vsim": "Launch",
        "nclaunch": "Launch",
        "launchVCS": "Launch",
        "hdldaemon": "Server",
        "pingHdlSim": "Block",
        "waitForHdlClient": "Wait",
        "dec2mvl": "Convert",
    }
    SIMULATOR = {
        "hdlcosim": "HDLSimulator",
        "vsim": "ModelSim",
        "nclaunch": "Xcelium",
        "launchVCS": "VCS",
        "hdldaemon": "MATLAB",
        "pingHdlSim": "HDLSimulator",
        "waitForHdlClient": "HDLSimulator",
        "dec2mvl": "None",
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
            extra = {
                "Message": NO_ENGINE,
                "Kind": KIND[name],
                "Mode": MODE[name],
                "Simulator": SIMULATOR[name],
                "HasCompatModel": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0)}
            if name == "hdlcosim":
                extra["HasSystemObject"] = sc(0)
            elif name in ("vsim", "nclaunch",
                          "launchVCS"):
                extra["HasSimulatorProcess"] = sc(0)
            elif name == "hdldaemon":
                extra["HasServer"] = sc(0)
            elif name == "pingHdlSim":
                extra["Timeout"] = sc(dim1)
                extra["Blocked"] = sc(0)
            elif name == "waitForHdlClient":
                extra["Timeout"] = sc(dim1)
                extra["EventID"] = sc(dim2)
                extra["Blocked"] = sc(0)
            elif name == "dec2mvl":
                width = int(dim2)
                truncated = (int(dim1) % (1 << width)
                             if width else 0)
                extra["Value"] = sc(dim1)
                extra["Width"] = sc(dim2)
                extra["TruncatedValue"] = sc(truncated)
                extra["BitCount"] = sc(
                    bin(truncated).count("1"))
            return augment(obj, extra)
        return fn

    OVERRIDE_FNS = {nm: _override(nm) for nm in KIND}

    # ---------- new plain names (D8) ----------
    def _new(name, code, kind, simulator, dim1, dim2,
             total, nargs, texts, extra_sum, specific):
        n_compat = store(dim1, dim2, "new:" + name)
        d = {
            "Type": name, "Kind": kind,
            "Simulator": simulator,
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

    def mvl2dec(it, a):
        name = "mvl2dec"
        if not 1 <= len(a) <= 2:
            err(name, "bits و Signed اختیاری لازم است")
        bits = text(name, a[0], "bits")
        if len(bits) > 52 or any(
                c not in "01" for c in bits):
            err(name, "bits رشتهٔ ‎'0' و ‎'1' لازم است")
        signed = (posint(name, a[1], "Signed", 0, 1)
                  if len(a) == 2 else 0)
        unsigned = int(bits, 2)
        decimal = unsigned
        if signed and bits[0] == "1":
            decimal = unsigned - (1 << len(bits))
        return _new(
            name, 9, "MVLToDecimal", "None",
            len(bits), signed, len(bits), len(a),
            [bits], unsigned,
            {"NumBits": sc(len(bits)),
             "Signed": sc(signed),
             "DecimalValue": sc(decimal),
             "UnsignedValue": sc(unsigned)})

    def notifyMatlabServer(it, a):
        name = "notifyMatlabServer"
        if not 1 <= len(a) <= 2:
            err(name, "eventID و Port اختیاری لازم "
                      "است")
        event = posint(name, a[0], "eventID", 1)
        port = (posint(name, a[1], "Port", 0, 65535)
                if len(a) == 2 else 0)
        return _new(
            name, 10, "NotifyMatlabServer",
            "HDLSimulator", event, port, len(a),
            len(a), [], 0,
            {"EventID": sc(event), "Port": sc(port),
             "Sent": sc(0)})

    def _loader(name, code, kind, simulator, flag):
        def fn(it, a):
            if not 1 <= len(a) <= 2:
                err(name, "instance و Port اختیاری "
                          "لازم است")
            instance = text(name, a[0], "instance")
            port = (posint(name, a[1], "Port", 0, 65535)
                    if len(a) == 2 else 0)
            specific = {
                "InstanceLength": sc(len(instance)),
                "Port": sc(port), flag: sc(0)}
            if kind.endswith("SystemObject"):
                specific["HasSystemObject"] = sc(0)
            return _new(
                name, code, kind, simulator,
                len(instance), port, len(a), len(a),
                [instance], 0, specific)
        return fn

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "mvl2dec": (
            mvl2dec,
            "mvl2dec\nحساب تحلیلی تبدیل بردار منطقی به "
            "دهدهی در رجیستری سازگاری؛ عدد دهدهی "
            "برنمی‌گردد و Connected صفر است.\n"
            "مثال: h=mvl2dec('10101',0);"
            " s=h.DecimalValue;", (-1, 1)),
        "notifyMatlabServer": (
            notifyMatlabServer,
            "notifyMatlabServer\nنشاندن تحلیلی شناسهٔ "
            "رویداد در رجیستری سازگاری؛ چیزی به سرور "
            "فرستاده نمی‌شود و Connected صفر است.\n"
            "مثال: h=notifyMatlabServer(5,5002);"
            " s=h.EventID;", (-1, 1)),
        "hdlsimmatlab": (
            _loader("hdlsimmatlab", 11,
                    "XceliumLoadMatlab", "Xcelium",
                    "Loaded"),
            "hdlsimmatlab\nنشاندن تحلیلی بارگذاری "
            "نمونهٔ Xcelium در رجیستری سازگاری؛ "
            "بارگذاری‌ای نیست و Launched صفر است.\n"
            "مثال: h=hdlsimmatlab('work.osc_top',4449);"
            " s=h.InstanceLength;", (-1, 1)),
        "hdlsimmatlabsysobj": (
            _loader("hdlsimmatlabsysobj", 12,
                    "XceliumLoadSystemObject", "Xcelium",
                    "Loaded"),
            "hdlsimmatlabsysobj\nنشاندن تحلیلی بارگذاری "
            "نمونهٔ Xcelium برای شیء System در رجیستری "
            "سازگاری؛ بارگذاری‌ای نیست و Launched صفر "
            "است.\n"
            "مثال: h=hdlsimmatlabsysobj('work.parse',"
            "4449); s=h.InstanceLength;", (-1, 1)),
        "matlabcp": (
            _loader("matlabcp", 13,
                    "MatlabComponent", "HDLSimulator",
                    "Associated"),
            "matlabcp\nنشاندن تحلیلی پیوند تابع مؤلفهٔ "
            "MATLAB در رجیستری سازگاری؛ پیوندی نیست و "
            "Connected صفر است.\n"
            "مثال: h=matlabcp('work.parse',4449);"
            " s=h.InstanceLength;", (-1, 1)),
        "matlabtb": (
            _loader("matlabtb", 14,
                    "MatlabTestbench", "HDLSimulator",
                    "Scheduled"),
            "matlabtb\nنشاندن تحلیلی زمان‌بندی تست‌بنچ "
            "MATLAB در رجیستری سازگاری؛ زمان‌بندی‌ای "
            "نیست و Connected صفر است.\n"
            "مثال: h=matlabtb('work.parse',4449);"
            " s=h.InstanceLength;", (-1, 1)),
        "vsimmatlab": (
            _loader("vsimmatlab", 15,
                    "ModelSimLoadMatlab", "ModelSim",
                    "Loaded"),
            "vsimmatlab\nنشاندن تحلیلی بارگذاری نمونهٔ "
            "ModelSim در رجیستری سازگاری؛ بارگذاری‌ای "
            "نیست و Launched صفر است.\n"
            "مثال: h=vsimmatlab('work.parse',4449);"
            " s=h.InstanceLength;", (-1, 1)),
        "vsimmatlabsysobj": (
            _loader("vsimmatlabsysobj", 16,
                    "ModelSimLoadSystemObject",
                    "ModelSim", "Loaded"),
            "vsimmatlabsysobj\nنشاندن تحلیلی بارگذاری "
            "نمونهٔ ModelSim برای شیء System در "
            "رجیستری سازگاری؛ بارگذاری‌ای نیست و "
            "Launched صفر است.\n"
            "مثال: h=vsimmatlabsysobj('work.parse',"
            "4449); s=h.InstanceLength;", (-1, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
