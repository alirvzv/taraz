# -*- coding: utf-8 -*-
"""گام ۷۵۳ — سازگاری Simscape Electrical (لاین ۱):
نقص‌های D1 تا D8 گام ۷۵۰ (fuzz750-fa.md). ثبت با glob
خودکار ext_compat* پس از ext_fuzz750 و ext_compat749؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد. مدار
شبیه‌سازی‌شدهٔ گام ۷۵۰ در رجیستری کناری این فایل با
IDهای بالای ۷۵۳۰۰۰۰۰۰ و رجیستری نام مدل نگه داشته
می‌شود تا class و نام مدل و نحو متدی و انتساب ویژگی
عدد واقعی داشته باشند؛ هستهٔ عددی ماندگار و پخش بار
و خط و کابل و هارمونیک و کائر به پیاده‌سازی گام ۷۵۰
واگذار می‌شود تا سبد فازینگ آن نشکند.
۴ نام تازهٔ مستند رسمی MathWorks (غیبت هر ۴ پیش از
ساخت در برابر mr.BUILTINS با جمع کل ۶۰۲۸ راستی‌آزمایی
شد و جمع با لاین‌های موازی در حرکت است):
power_fftscope و spsConversionFindBlocks و
spsConversionAssistant و ee_updateSolver.
۳۸ override: ۲۶ نام گام ۷۵۰ و ۱۲ نام عمومی class و
isa و isobject و properties و methods و get و set و
isvalid و eq و ne و delete و copyobj با واگذاری به
رفتار پیشین برای ورودی غیرمدار. قراردادها از صفحه‌های
رسمی MathWorks خوانده شد: power_analyze('sys',
'structure'/'sort'/'ss'/'getSwitchStatus'/
'setSwitchStatus') و خروجی‌های چندگانهٔ آن،
power_lineparam('new'/LDATA/'MYLINEDATA'/'BLK') با
units متریک و انگلیسی و frequency پیش‌فرض ۶۰ و
groundResistivity، ee_plotHarmonics با nHarmonic
پیش‌فرض ۳۰ و nPeriodOfInterest پیش‌فرض ۱۲ و
offsetOfInterest پیش‌فرض ۰ و تشخیص بسامد اصلی از
عبور آستانه در ee_getHarmonics،
ee_generateIdealPMSMfluxData با شبکهٔ dq سه‌بعدی و
abc چهاربعدی و خروجی‌های [F,T,dFdA,dFdB,dFdC,dFdX]،
ee_importDeviceParameters(file,format,blockPath)،
ee_comtradeDataset با ساختار Configuration و Data و
Information، power_fftscope با ساختار ScopeData و
میدان‌های FFTDATA، spsConversionAssistant و
spsConversionFindBlocks برای تبدیل مدل SPS، و
ee_updateSolver برای بهینه‌سازی تنظیمات حل‌گر
Partitioning.
D1 نیمه‌بسته: class مدار 'Simulink.BlockDiagram'
می‌دهد و Blocks شامل Powergui است و نحو متدی و get
و set و properties و methods و isa و isobject و eq
و ne و isvalid و copyobj مستقل و delete برقرار است
و روی ورودی دیگر به رفتار پیشین واگذار می‌شود؛ مدل
واقعی سیمولینک و بلوک واقعی Powergui نیست و دسترسی
ویژگی پس از delete خطا نمی‌دهد و سنجاق دارد.
D2 نیمه‌بسته: نام مدل ثبت‌شده در power_new در
power_analyze و power_statespace و
power_steadystate و power_init و power_initstates
و power_loadflow و power_report و power_customize
و ee_getBillOfMaterials پذیرفته می‌شود و حالت‌های
sort و ss و getSwitchStatus و setSwitchStatus و
خروجی ۱۳گانهٔ power_analyze هست و نام مدل ناشناخته
خطای صادقانه می‌دهد؛ حل‌گر واقعی Simscape و کلید و
دیود و ماشین و پخش بار نامتعادل نیست و حالت net
فایل نمی‌نویسد و سنجاق دارد.
D3 نیمه‌بسته: ee_getHarmonics بسامد اصلی را از عبور
آستانهٔ صعودی برآورد می‌کند و گرهٔ لاگ شبیه‌سازی
struct با Time و Values می‌پذیرد و
ee_plotHarmonics در جملهٔ بی‌خروجی تهی برمی‌گرداند
و با انتساب درصد هارمونیک می‌دهد؛ نمودار میله‌ای
واقعی کشیده نمی‌شود و سنجاق ماند.
D4 نیمه‌بسته: units انگلیسی خط (اینچ و فوت) به
متریک بدل می‌شود و groundResistivity صفر مقاومت
برگشت زمین را صفر می‌کند و آرگومان دوم بلوک RLC خط
و کابل را روی مدار می‌نشاند و کابل امپدانس مشخصه و
سرعت انتشار می‌دهد؛ فایل MAT خوانده نمی‌شود و
برازش وابسته‌به‌بسامد و اثر پوستی نیست و سنجاق ماند.
D5 نیمه‌بسته: power_hysteresis از منحنی عددی
بیشینهٔ شیب و اتلاف انرژی چرخه می‌افزاید؛ ابزار
طراحی GUI نیست و فراخوانی بی‌آرگومان خطای صادقانه
می‌دهد و سنجاق ماند.
D6 نیمه‌بسته: ee_comtradeDataset ساختارهای تودرتوی
Configuration و Data و Information می‌دهد و
ee_importDeviceParameters متن XML درون‌خطی را
تجزیه می‌کند؛ فایل COMTRADE و XML از دیسک خوانده
نمی‌شود و سنجاق ماند.
D7 نیمه‌بسته: شبکهٔ جریان و زاویهٔ dq دادهٔ
سه‌بعدی و abc دادهٔ چهاربعدی شار فاز A و گشتاور بر
جفت‌قطب و مشتق‌های جزئی dFdA تا dFdX می‌سازد و
حالت اسکالر گام ۷۵۰ دست‌نخورده ماند؛ دادهٔ FEM
واقعی و شمار جفت‌قطب در ورودی نیست و سنجاق دارد.
D8 نیمه‌بسته: ee_getEfficiency و خلاصه و سری تلفات
و dv/dt گرهٔ لاگ شبیه‌سازی struct می‌پذیرند و
spsConversionFindBlocks بلوک‌های SPS مدار و
spsConversionAssistant گزارش تبدیل و ee_updateSolver
تنظیم حل‌گر Partitioning روی مدار شبیه‌سازی هست؛
لاگ و مدل واقعی و گزارش HTML و SPICE و ROM و
subcircuit2ssc و generateSemiconductorSwitchROM و
مانند آن‌ها نیست و صادقانه غایب و سنجاق‌اند.
حدس‌های برچسب‌خورده: نام بلوک‌های Blocks و حل‌گر
پیش‌فرض Continuous و روش‌های methods مدار، شکل
struct حالت sort و ss و getSwitchStatus، گرهٔ لاگ
Time/Values و میدان‌های LoadPower و LossPower و
PowerDissipated، تبدیل مقاومت بر مایل در units
انگلیسی، نشاندن RLC خط و کابل روی مدار با آرگومان
بلوک، فاز سینوسی power_fftscope و بسامد و
maxFrequency پیش‌فرض آن، سلولی بودن خروجی
spsConversionFindBlocks و شکل گزارش تبدیل، بازگشت
مدار از ee_updateSolver، زاویهٔ الکتریکی برابر
زاویهٔ روتور در PMSM (جفت‌قطب یک)، و بازگشت درصد
هارمونیک با انتساب در ee_plotHarmonics. هیچ معنای
ساختگی تمام‌بسته اعلام نشد.
"""
import copy
import math
import re

PROPS = ["Name", "R", "L", "C", "Vs", "Frequency", "X0",
         "SlackVoltage", "LineR", "LineX", "LoadP",
         "LoadQ", "Customized", "Converted", "Blocks",
         "Powergui", "Solver", "Simulated"]
WRITABLE = {"R", "L", "C", "Vs", "Frequency", "X0",
            "SlackVoltage", "LineR", "LineX", "LoadP",
            "LoadQ", "Customized", "Converted", "Solver"}
METHODS = ("power_analyze", "power_statespace",
           "power_steadystate", "power_init",
           "power_initstates", "power_loadflow",
           "power_report", "power_customize",
           "ee_getBillOfMaterials",
           "spsConversionFindBlocks",
           "spsConversionAssistant", "ee_updateSolver",
           "properties", "methods", "get", "set",
           "isvalid", "delete", "copyobj", "isa",
           "isobject")
BLOCKS = ["Powergui", "Vs", "R", "L", "C"]
EPS0 = 8.8541878128e-12


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    cat = "SimscapeElectrical"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_ARITY = dict(_mr.BUILTIN_ARITY)
    ORIG_CAT = {}
    for _title, _names in _mr._HELP_CATEGORIES:
        for _n in _names:
            ORIG_CAT.setdefault(_n, _title)
    PREV_ASSIGN = getattr(
        _mr, "_HANDLE_STRUCT_ASSIGN_HOOK", None)
    PREV_BINOP = getattr(_mr, "_SYS_BINOP_HOOK", None)

    S = {"objs": {}, "models": {}, "next": 753000001}

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def sc(x):
        return np.array([[x]])

    def lg(x):
        return np.array([[bool(x)]])

    def empty():
        return np.empty((0, 0))

    def nout(it):
        stack = getattr(it, "_nout_stack", [1])
        return stack[-1] if stack else 1

    def scalar(name, v, what="مقدار"):
        try:
            a = np.asarray(as_array(v), dtype=float)
        except Exception:
            err(name, f"{what} عددی لازم است")
        if a.size != 1 or not np.isfinite(a.ravel()[0]):
            err(name, f"{what} اسکالر متناهی باشد")
        return float(a.ravel()[0])

    def vec(name, v, what="بردار"):
        try:
            a = np.asarray(as_array(v), dtype=float).ravel()
        except Exception:
            err(name, f"{what} عددی لازم است")
        if a.size == 0 or not np.all(np.isfinite(a)):
            err(name, f"{what} متناهی و ناتهی باشد")
        return a

    def text_arg(name, v, what="متن"):
        t = text_of(v)
        if t is None or not t:
            err(name, f"{what} متن لازم است")
        return t

    def pairs(name, a):
        if len(a) % 2:
            err(name, "جفت نام-مقدار لازم است")
        out = {}
        for i in range(0, len(a), 2):
            k = text_of(a[i])
            if k is None:
                err(name, "جفت نام-مقدار لازم است")
            out[k] = a[i + 1]
        return out

    def struct(d):
        return StructArray(list(d), [[d]])

    def is_struct(v):
        return isinstance(v, StructArray) and v.size == 1

    def fields(v):
        return v.data[0][0] if is_struct(v) else {}

    def field(v, names, default=None):
        d = fields(v)
        for n in names:
            if n in d:
                return d[n]
        return default

    def num(d, k, default=0.0):
        if k not in d:
            return float(default)
        return float(np.asarray(d[k], dtype=float)
                     .ravel()[0])

    # ---------- registry / circuit struct ----------
    def id_of(v):
        if is_struct(v) and "Id" in v.fields:
            try:
                return int(np.asarray(
                    v.data[0][0]["Id"], dtype=float)
                    .ravel()[0])
            except Exception:
                return None
        return None

    def rec_of(v):
        rid = id_of(v)
        if rid is None:
            return None
        rec = S["objs"].get(rid)
        if rec is None:
            return None
        if text_of(fields(v).get("Type", "")) \
                != "spsCircuit":
            return None
        rec["struct"] = v
        return rec

    def inject(obj):
        for m in METHODS:
            if m not in obj.fields:
                obj.fields.append(m)
            if m in obj.data[0][0] and isinstance(
                    obj.data[0][0][m],
                    _mr.FunctionHandle):
                continue
            body = ("call", m, [("var", "self753"),
                                ("cellindex",
                                 ("var", "varargin"),
                                 [("colon",)])])
            obj.data[0][0][m] = _mr.FunctionHandle(
                params=["varargin"], body=body,
                captured={"self753": obj})
        return obj

    def make_circuit(name="circuit", R=1.0, L=0.01,
                     C=1e-4, Vs=1.0, freq=60.0,
                     register_model=True):
        rid = S["next"]
        S["next"] += 1
        d = {"Type": "spsCircuit", "Id": sc(float(rid)),
             "Name": name, "R": sc(R), "L": sc(L),
             "C": sc(C), "Vs": sc(Vs),
             "Frequency": sc(freq),
             "X0": np.zeros((1, 2)),
             "SlackVoltage": sc(1.0),
             "LineR": sc(0.01), "LineX": sc(0.05),
             "LoadP": sc(0.5), "LoadQ": sc(0.2),
             "Customized": sc(0.0), "Converted": sc(0.0),
             "Blocks": CellArray([list(BLOCKS)]),
             "Powergui": struct({
                 "Type": "powergui",
                 "Solver": "Continuous",
                 "Frequency": sc(freq),
                 "Simulated": sc(1.0)}),
             "Solver": "Continuous", "Simulated": sc(1.0)}
        obj = inject(struct(d))
        rec = {"id": rid, "name": name, "deleted": False,
               "struct": obj}
        S["objs"][rid] = rec
        if register_model:
            S["models"][name] = rid
        return obj

    def check_rlc(name, d):
        R, L, C = num(d, "R", 1.0), num(d, "L", 0.01), \
            num(d, "C", 1e-4)
        if R < 0 or L <= 0 or C <= 0:
            err(name, "R نامنفی و L و C مثبت باشند")
        return R, L, C

    def resolve(name, v):
        """Circuit struct from struct / model name /
        [R L C] vector (step-750 form)."""
        t = text_of(v)
        if t is not None:
            rid = S["models"].get(t)
            rec = S["objs"].get(rid) if rid else None
            if rec is None or rec["deleted"]:
                err(name, f"مدل ثبت‌نشده: {t}")
            return rec["struct"]
        if is_struct(v):
            if text_of(fields(v).get("Type", "")) \
                    != "spsCircuit":
                err(name, "مدار Simscape Electrical لازم است")
            rec = rec_of(v)
            if rec is not None and rec["deleted"]:
                err(name, "مدار حذف شده است")
            return v
        a = vec(name, v, "rlc")
        if a.size != 3:
            err(name, "مدار یا نام مدل یا [R L C] لازم است")
        return make_circuit(R=a[0], L=a[1], C=a[2],
                            register_model=False)

    def plain(v):
        """Step-750-shaped struct for ORIG delegation."""
        d = fields(v)
        return struct({
            "Type": "spsCircuit",
            "Name": d.get("Name", "circuit"),
            "R": sc(num(d, "R", 1.0)),
            "L": sc(num(d, "L", 0.01)),
            "C": sc(num(d, "C", 1e-4)),
            "Vs": sc(num(d, "Vs", 1.0)),
            "Frequency": sc(num(d, "Frequency", 60.0)),
            "X0": np.asarray(d.get("X0", np.zeros((1, 2))),
                             dtype=float),
            "SlackVoltage": sc(num(d, "SlackVoltage", 1.0)),
            "LineR": sc(num(d, "LineR", 0.01)),
            "LineX": sc(num(d, "LineX", 0.05)),
            "LoadP": sc(num(d, "LoadP", 0.5)),
            "LoadQ": sc(num(d, "LoadQ", 0.2)),
            "Customized": sc(num(d, "Customized", 0.0))})

    def delegate(name, it, a):
        return ORIG[name](it, a)

    # ---------- power_* ----------
    def power_new(it, a):
        name, rest = "circuit", list(a)
        if rest and text_of(rest[0]) is not None:
            name = text_arg("power_new", rest.pop(0),
                            "name")
        kw = {}
        allowed = {"R": "R", "L": "L", "C": "C",
                   "Vs": "Vs", "Frequency": "freq"}
        for k, v in pairs("power_new", rest).items():
            if k not in allowed:
                err("power_new", f"ویژگی ناشناخته: {k}")
            kw[allowed[k]] = scalar("power_new", v, k)
        obj = make_circuit(name, **kw)
        check_rlc("power_new", fields(obj))
        if num(fields(obj), "Frequency") <= 0:
            err("power_new", "Frequency مثبت باشد")
        return obj

    def sps_structure(it, obj):
        return delegate("power_analyze", it,
                        [plain(obj), "structure"])

    def power_analyze(it, a):
        if len(a) not in (1, 2, 3):
            err("power_analyze", "مدار یا نام مدل لازم است")
        obj = resolve("power_analyze", a[0])
        mode = text_arg("power_analyze", a[1], "mode") \
            if len(a) >= 2 else None
        if mode == "net":
            err("power_analyze",
                "حالت net فایل نت‌لیست نمی‌نویسد")
        if mode == "sort":
            return struct({
                "Type": "spsSort",
                "circuit": fields(obj).get("Name",
                                           "circuit"),
                "Blocks": CellArray([list(BLOCKS)]),
                "RlcBranch": CellArray([["R", "L", "C"]]),
                "Switches": CellArray([[]]),
                "NumBlocks": sc(float(len(BLOCKS))),
                "NumStates": sc(2.0),
                "Simulated": sc(1.0)})
        if mode == "getSwitchStatus":
            return struct({
                "Type": "switchStatus",
                "Names": CellArray([[]]),
                "Status": empty(),
                "NumSwitches": sc(0.0),
                "Simulated": sc(1.0)})
        if mode == "setSwitchStatus":
            if len(a) != 3:
                err("power_analyze",
                    "setSwitchStatus به SW نیاز دارد")
            return sps_structure(it, obj)
        if mode == "ss":
            stack = getattr(it, "_nout_stack", None)
            if stack:
                stack.append(4)
            try:
                A, B, Cm, D = delegate(
                    "power_statespace", it, [plain(obj)])
            finally:
                if stack:
                    stack.pop()
            return struct({"Type": "ss", "A": A, "B": B,
                           "C": Cm, "D": D, "Ts": sc(0.0),
                           "Simulated": sc(1.0)})
        if mode not in (None, "structure"):
            err("power_analyze", f"حالت ناشناخته: {mode}")
        sps = sps_structure(it, obj)
        if nout(it) > 1:
            d = fields(sps)
            return multi_out(it, [
                d["A"], d["B"], d["C"], d["D"], d["x0"],
                d["states"], d["inputs"], d["outputs"],
                d["uss"], d["xss"], d["yss"],
                d["frequencies"], d["Hlin"]])
        return sps

    def power_statespace(it, a):
        if len(a) != 1:
            err("power_statespace", "مدار لازم است")
        return delegate("power_statespace", it,
                        [plain(resolve(
                            "power_statespace", a[0]))])

    def power_steadystate(it, a):
        if len(a) != 1:
            err("power_steadystate", "مدار لازم است")
        return delegate("power_steadystate", it,
                        [plain(resolve(
                            "power_steadystate", a[0]))])

    def power_init(it, a):
        if len(a) != 2:
            err("power_init", "مدار و x0 لازم است")
        obj = resolve("power_init", a[0])
        x0 = vec("power_init", a[1], "x0")
        if x0.size != 2:
            err("power_init", "x0 دو حالت دارد")
        fields(obj)["X0"] = x0.reshape(1, 2)
        return obj

    def power_initstates(it, a):
        if len(a) != 1:
            err("power_initstates", "مدار لازم است")
        return delegate("power_initstates", it,
                        [plain(resolve(
                            "power_initstates", a[0]))])

    def power_loadflow(it, a):
        if len(a) != 1:
            err("power_loadflow", "مدار لازم است")
        return delegate("power_loadflow", it,
                        [plain(resolve(
                            "power_loadflow", a[0]))])

    def power_report(it, a):
        if len(a) != 1:
            err("power_report", "مدار لازم است")
        return delegate("power_report", it,
                        [plain(resolve(
                            "power_report", a[0]))])

    def power_customize(it, a):
        if len(a) != 1:
            err("power_customize", "مدار لازم است")
        obj = resolve("power_customize", a[0])
        fields(obj)["Customized"] = sc(1.0)
        return obj

    def load_onto_block(name, a, r_val, x_val):
        if len(a) < 2:
            return
        obj = resolve(name, a[1])
        fields(obj)["LineR"] = sc(r_val)
        fields(obj)["LineX"] = sc(x_val)

    def power_lineparam(it, a):
        if len(a) not in (1, 2):
            err("power_lineparam", "LDATA یا 'new' لازم است")
        if text_of(a[0]) is not None:
            if text_arg("power_lineparam", a[0]) != "new":
                err("power_lineparam",
                    "فایل MAT خوانده نمی‌شود")
            out = delegate("power_lineparam", it, a[:1])
            d = fields(out)
            d["comments"] = ""
            if "comments" not in out.fields:
                out.fields.append("comments")
            return out
        if not is_struct(a[0]) or text_of(
                fields(a[0]).get("Type", "")) != "lineData":
            err("power_lineparam", "ساختار lineData لازم است")
        d0 = dict(fields(a[0]))
        units = text_of(d0.get("units", "metric")) \
            or "metric"
        conv = dict(d0)
        if units.lower() == "english":
            # GMR/Radius inches, Spacing/Height feet,
            # ResistancePerKm read as ohm/mile (guess)
            conv["GMR"] = sc(num(d0, "GMR") * 0.0254)
            conv["Radius"] = sc(num(d0, "Radius") * 0.0254)
            conv["Spacing"] = sc(num(d0, "Spacing")
                                 * 0.3048)
            conv["Height"] = sc(num(d0, "Height") * 0.3048)
            conv["ResistancePerKm"] = sc(
                num(d0, "ResistancePerKm") / 1.609344)
        elif units.lower() != "metric":
            err("power_lineparam",
                f"units ناشناخته: {units}")
        out = delegate("power_lineparam", it,
                       [struct(conv)])
        d = fields(out)
        if num(d0, "groundResistivity", 100.0) == 0:
            r_earth = 9.8696e-4 * num(d0, "frequency",
                                      60.0)
            d["R"] = np.asarray(d["R"], dtype=float) \
                - r_earth
        # restore caller's geometry/units
        for k in ("units", "GMR", "Radius", "Spacing",
                  "Height", "ResistancePerKm",
                  "frequency", "groundResistivity"):
            if k in d0:
                d[k] = d0[k]
        f = num(d0, "frequency", 60.0)
        load_onto_block(
            "power_lineparam", a,
            float(np.asarray(d["R"])[0, 0]),
            2 * math.pi * f
            * float(np.asarray(d["L"])[0, 0]))
        return out

    def power_cableparam(it, a):
        if len(a) not in (1, 2):
            err("power_cableparam",
                "CDATA یا 'new' لازم است")
        out = delegate("power_cableparam", it, a[:1])
        d = fields(out)
        if "R" in d and "L" in d and "C" in d:
            L, C = num(d, "L"), num(d, "C")
            for k, v in (
                    ("CharacteristicImpedance",
                     math.sqrt(L / C)),
                    ("PropagationVelocity",
                     1.0 / math.sqrt(L * C))):
                d[k] = sc(v)
                if k not in out.fields:
                    out.fields.append(k)
            f = 60.0
            load_onto_block("power_cableparam", a,
                            num(d, "R"),
                            2 * math.pi * f * L)
        return out

    def power_hysteresis(it, a):
        if len(a) == 0:
            err("power_hysteresis",
                "ابزار طراحی GUI در دسترس نیست")
        out = delegate("power_hysteresis", it, a)
        i = vec("power_hysteresis", a[0], "i")
        phi = vec("power_hysteresis", a[1], "phi")
        d = fields(out)
        di = np.diff(i)
        slopes = np.diff(phi)[di != 0] / di[di != 0] \
            if np.any(di != 0) else np.array([0.0])
        for k, v in (
                ("MaxSlope", float(np.max(np.abs(slopes)))),
                ("EnergyLossPerCycle",
                 num(d, "LoopArea")),
                ("SaturationCurrent",
                 float(i[np.argmax(phi)]))):
            d[k] = sc(v)
            if k not in out.fields:
                out.fields.append(k)
        return out

    # ---------- harmonics / logging node ----------
    def node_signal(name, v):
        """(t, x) from simulated logging-node struct."""
        t = field(v, ("Time", "time"))
        x = field(v, ("Values", "values", "Value",
                      "value"))
        if t is None or x is None:
            return None
        tv = vec(name, t, "Time")
        xv = np.asarray(as_array(x), dtype=float)
        if xv.ndim == 2 and xv.shape[0] == tv.size \
                and xv.shape[1] > 1:
            xv = xv[:, 0]
        xv = xv.ravel()
        if tv.size != xv.size or tv.size < 2:
            err(name, "Time و Values هم‌اندازه باشند")
        return tv, xv

    def estimate_f0(name, x, fs, offset=0.0):
        y = x - offset
        idx = np.where((y[:-1] < 0) & (y[1:] >= 0))[0]
        tc = []
        if y.size > 1 and y[0] <= 0 < y[1]:
            tc.append(0.0)
        for k in idx:
            frac = -y[k] / (y[k + 1] - y[k]) \
                if y[k + 1] != y[k] else 0.0
            tc.append((k + frac) / fs)
        if len(tc) < 2:
            err(name, "عبور آستانه برای برآورد f0 نیست")
        return (len(tc) - 1) / (tc[-1] - tc[0])

    def harmonics_args(name, a):
        """Return (x, fs, f0, nh) for all accepted forms."""
        if a and is_struct(a[0]):
            got = node_signal(name, a[0])
            if got is None:
                err(name, "گرهٔ لاگ Time/Values لازم است")
            t, x = got
            dt = np.diff(t)
            if np.any(dt <= 0):
                err(name, "زمان صعودی باشد")
            fs = 1.0 / float(np.median(dt))
            nh = int(scalar(name, a[1], "nh")) \
                if len(a) >= 2 else 30
            return x, fs, estimate_f0(name, x, fs), nh
        if len(a) not in (2, 3, 4):
            err(name, "x و fs لازم است")
        x = vec(name, a[0], "x")
        fs = scalar(name, a[1], "fs")
        if fs <= 0:
            err(name, "fs مثبت باشد")
        f0 = scalar(name, a[2], "f0") if len(a) >= 3 \
            else estimate_f0(name, x, fs)
        nh = int(scalar(name, a[3], "nh")) \
            if len(a) == 4 else 30
        return x, fs, f0, nh

    def ee_get_harmonics(it, a):
        x, fs, f0, nh = harmonics_args(
            "ee_getHarmonics", a)
        return delegate("ee_getHarmonics", it,
                        [x.reshape(1, -1), sc(fs), sc(f0),
                         sc(float(nh))])

    def ee_plot_harmonics(it, a):
        x, fs, f0, nh = harmonics_args(
            "ee_plotHarmonics", a)
        pct = delegate("ee_plotHarmonics", it,
                       [x.reshape(1, -1), sc(fs), sc(f0),
                        sc(float(nh))])
        if nout(it) == 0:
            return empty()
        return pct

    def ee_thd(it, a):
        return delegate("ee_calculateThdPercent", it, a)

    def ee_efficiency(it, a):
        if a and text_of(a[0]) is not None:
            if len(a) not in (2, 4):
                err("ee_getEfficiency",
                    "شناسهٔ بار و گرهٔ لاگ لازم است")
            node = a[1]
            if not is_struct(node):
                err("ee_getEfficiency",
                    "گرهٔ لاگ struct لازم است")
            load = field(node, ("LoadPower", "loadPower"))
            loss = field(node, ("LossPower", "lossPower",
                                "NonLoadPower"))
            if load is None or loss is None:
                err("ee_getEfficiency",
                    "LoadPower و LossPower لازم است")
            pload = float(np.sum(vec(
                "ee_getEfficiency", load, "LoadPower")))
            ploss = float(np.sum(vec(
                "ee_getEfficiency", loss, "LossPower")))
            if pload < 0 or ploss < 0 \
                    or pload + ploss <= 0:
                err("ee_getEfficiency",
                    "توان‌ها نامنفی باشند")
            eff = 100.0 * pload / (pload + ploss)
            if nout(it) > 1:
                table = struct({
                    "Type": "lossesTable",
                    "LoadPower": sc(pload),
                    "LossPower": sc(ploss),
                    "Simulated": sc(1.0)})
                return multi_out(it, [sc(eff), table])
            return sc(eff)
        return delegate("ee_getEfficiency", it, a)

    def loss_node(name, v):
        if not is_struct(v):
            return None
        p = field(v, ("PowerDissipated",
                      "power_dissipated", "Losses",
                      "losses"))
        if p is None:
            return None
        m = np.asarray(as_array(p), dtype=float)
        if m.ndim == 1:
            m = m.reshape(-1, 1)
        t = field(v, ("Time", "time"))
        tv = vec(name, t, "Time") if t is not None \
            else np.arange(m.shape[0], dtype=float)
        if tv.size != m.shape[0]:
            err(name, "Time و PowerDissipated هم‌اندازه باشند")
        return tv, m

    def ee_loss_summary(it, a):
        got = loss_node("ee_getPowerLossSummary", a[0]) \
            if a else None
        if got is None:
            return delegate("ee_getPowerLossSummary",
                            it, a)
        t, m = got
        total_series = np.sum(m, axis=1)
        energy = float((getattr(np, "trapezoid", None) or np.trapz)(total_series, t))
        dur = float(t[-1] - t[0]) if t.size > 1 else 1.0
        return struct({
            "Type": "powerLossSummary",
            "Total": sc(float(np.mean(total_series))),
            "Mean": sc(float(np.mean(total_series))),
            "Max": sc(float(np.max(total_series))),
            "RMS": sc(float(math.sqrt(
                np.mean(total_series ** 2)))),
            "Energy": sc(energy),
            "Duration": sc(dur),
            "BlockMeanPower":
                np.mean(m, axis=0).reshape(1, -1),
            "Simulated": sc(1.0)})

    def ee_loss_series(it, a):
        got = loss_node("ee_getPowerLossTimeSeries",
                        a[0]) if a else None
        if got is None:
            return delegate("ee_getPowerLossTimeSeries",
                            it, a)
        t, m = got
        return np.sum(m, axis=1).reshape(1, -1)

    def ee_cauer(it, a):
        return delegate("ee_getCauerFromFoster", it, a)

    # ---------- PMSM flux grids ----------
    def park(th):
        c = [math.cos(th), math.cos(th - 2 * math.pi / 3),
             math.cos(th + 2 * math.pi / 3)]
        s = [math.sin(th), math.sin(th - 2 * math.pi / 3),
             math.sin(th + 2 * math.pi / 3)]
        T = np.array([[c[0], -s[0], 1.0],
                      [c[1], -s[1], 1.0],
                      [c[2], -s[2], 1.0]])
        Ti = (2.0 / 3.0) * np.array(
            [c, [-v for v in s], [0.5, 0.5, 0.5]])
        Tp = np.array([[-s[0], -c[0], 0.0],
                       [-s[1], -c[1], 0.0],
                       [-s[2], -c[2], 0.0]])
        Tip = (2.0 / 3.0) * np.array(
            [[-v for v in s], [-v for v in c],
             [0.0, 0.0, 0.0]])
        return T, Ti, Tp, Tip, c, s

    def pmsm_point(PM, Ld, Lq, L0, iabc, th):
        T, Ti, Tp, Tip, c, s = park(th)
        idq0 = Ti @ iabc
        psi_d = PM + Ld * idq0[0]
        psi_q = Lq * idq0[1]
        psi_0 = L0 * idq0[2]
        psi_a = c[0] * psi_d - s[0] * psi_q + psi_0
        torque = 1.5 * (psi_d * idq0[1]
                        - psi_q * idq0[0])
        dFd = []
        for k in range(3):
            dFd.append((2.0 / 3.0) * (
                Ld * c[0] * c[k] + Lq * s[0] * s[k])
                + L0 / 3.0)
        Ldiag = np.diag([Ld, Lq, L0])
        dpsi = (Tp @ Ldiag @ Ti
                + T @ Ldiag @ Tip) @ iabc
        dFdX = float(dpsi[0] - PM * s[0])
        return psi_a, torque, dFd, dFdX

    def pmsm_grid(name, a):
        if len(a) not in (7, 8):
            err(name, "PM و Ld و Lq و L0 و جریان و زاویه لازم است")
        PM, Ld, Lq, L0 = (scalar(name, v)
                          for v in a[:4])
        if Ld <= 0 or Lq <= 0 or L0 < 0:
            err(name, "اندوکتانس‌ها مثبت باشند")
        grids = [vec(name, v, "جریان") for v in a[4:]]
        for g in grids[:-1]:
            if g.size > 1 and np.any(np.diff(g) <= 0):
                err(name, "بردار جریان صعودی باشد")
        shape = tuple(g.size for g in grids)
        F = np.zeros(shape)
        Tq = np.zeros(shape)
        dA = np.zeros(shape)
        dB = np.zeros(shape)
        dC = np.zeros(shape)
        dX = np.zeros(shape)
        for idx in np.ndindex(*shape):
            vals = [grids[k][idx[k]]
                    for k in range(len(grids))]
            th = vals[-1]
            if len(a) == 7:
                T, _, _, _, _, _ = park(th)
                iabc = T @ np.array([vals[0], vals[1],
                                     0.0])
            else:
                iabc = np.array(vals[:3], dtype=float)
            psi_a, torque, dFd, dFdX = pmsm_point(
                PM, Ld, Lq, L0, iabc, th)
            F[idx] = psi_a
            Tq[idx] = torque
            dA[idx], dB[idx], dC[idx] = dFd
            dX[idx] = dFdX
        return F, Tq, dA, dB, dC, dX

    def is_grid(a):
        return any(np.asarray(as_array(v), dtype=float)
                   .size > 1 for v in a[4:]) \
            if len(a) >= 7 else False

    def ee_pmsm_flux(it, a):
        if len(a) == 7 and not is_grid(a):
            return delegate(
                "ee_generateIdealPMSMfluxData", it, a)
        outs = pmsm_grid("ee_generateIdealPMSMfluxData",
                         a)
        return multi_out(it, list(outs))

    def ee_flux_derivs(it, a):
        if len(a) == 7 and not is_grid(a):
            return delegate(
                "ee_calculateFluxPartialDerivatives",
                it, a)
        _, _, dA, dB, dC, dX = pmsm_grid(
            "ee_calculateFluxPartialDerivatives", a)
        return multi_out(it, [dA, dB, dC, dX])

    def ee_dvdt_summary(it, a):
        if a and is_struct(a[0]):
            got = node_signal("ee_getNodeDvDtSummary",
                              a[0])
            if got is None:
                err("ee_getNodeDvDtSummary",
                    "گرهٔ لاگ Time/Values لازم است")
            t, x = got
            d = np.diff(x) / np.diff(t)
            return struct({
                "Type": "dvDtSummary",
                "MaxAbs": sc(float(np.max(np.abs(d)))),
                "RMS": sc(float(math.sqrt(
                    np.mean(d ** 2)))),
                "MeanAbs": sc(float(np.mean(np.abs(d)))),
                "Simulated": sc(1.0)})
        return delegate("ee_getNodeDvDtSummary", it, a)

    def ee_dvdt_series(it, a):
        if a and is_struct(a[0]):
            got = node_signal("ee_getNodeDvDtTimeSeries",
                              a[0])
            if got is None:
                err("ee_getNodeDvDtTimeSeries",
                    "گرهٔ لاگ Time/Values لازم است")
            t, x = got
            return (np.diff(x) / np.diff(t)) \
                .reshape(1, -1)
        return delegate("ee_getNodeDvDtTimeSeries",
                        it, a)

    def ee_bom(it, a):
        if len(a) != 1:
            err("ee_getBillOfMaterials", "مدار لازم است")
        obj = resolve("ee_getBillOfMaterials", a[0])
        out = delegate("ee_getBillOfMaterials", it,
                       [plain(obj)])
        d = fields(out)
        d["Blocks"] = CellArray([list(BLOCKS)])
        if "Blocks" not in out.fields:
            out.fields.append("Blocks")
        return out

    def ee_comtrade(it, a):
        if not a:
            err("ee_comtradeDataset", "ماتریس داده لازم است")
        if len(a) > 1:
            kw = pairs("ee_comtradeDataset", a[1:])
            for k, v in kw.items():
                if k != "HeaderFileType" or text_of(v) \
                        not in ("text", "xml"):
                    err("ee_comtradeDataset",
                        f"گزینهٔ ناشناخته: {k}")
        out = delegate("ee_comtradeDataset", it, a[:1])
        m = np.asarray(as_array(a[0]), dtype=float)
        d = fields(out)
        nested = {
            "Configuration": struct({
                "NumChannels": d["NumChannels"],
                "SampleRate": d["SampleRate"],
                "Simulated": sc(1.0)}),
            "Data": struct({
                "Time": m[:, 0].reshape(-1, 1),
                "Channels": m[:, 1:],
                "ChannelMeans": d["ChannelMeans"]}),
            "Information": struct({
                "Duration": d["Duration"],
                "Simulated": sc(1.0)})}
        for k, v in nested.items():
            d[k] = v
            if k not in out.fields:
                out.fields.append(k)
        return out

    def ee_import_device(it, a):
        if a and text_of(a[0]) is not None and (
                len(a) == 1 or text_of(a[0]).lower()
                .endswith(".xml") or (
                    len(a) >= 2 and text_of(a[1])
                    in ("hitachi", "infineon",
                        "wolfspeed"))):
            t = text_of(a[0])
            if "<" in t:
                vals = {"Ron": 0.0, "Vf": 0.0,
                        "Eon": 0.0, "Eoff": 0.0}
                found = 0
                for k in vals:
                    m = re.search(
                        rf"<{k}>\s*([-+0-9.eE]+)\s*</{k}>"
                        rf"|{k}\s*=\s*\"([-+0-9.eE]+)\"",
                        t)
                    if m:
                        vals[k] = float(m.group(1)
                                        or m.group(2))
                        found += 1
                        if vals[k] < 0:
                            err("ee_importDeviceParameters",
                                f"{k} نامنفی باشد")
                if not found:
                    err("ee_importDeviceParameters",
                        "پارامتر شناخته‌شده در XML نیست")
                return struct({
                    "Type": "deviceParameters",
                    **{k: sc(v) for k, v in vals.items()},
                    "Simulated": sc(1.0)})
            err("ee_importDeviceParameters",
                "فایل XML از دیسک خوانده نمی‌شود")
        return delegate("ee_importDeviceParameters",
                        it, a)

    # ---------- new documented names ----------
    def power_fftscope(it, a):
        if len(a) not in (1, 2):
            err("power_fftscope", "ScopeData لازم است")
        fund = max_freq = start = cycles = None
        signal_idx = 1
        block_name = ""
        if is_struct(a[0]):
            d = fields(a[0])
            t = field(a[0], ("time", "Time"))
            sig = field(a[0], ("signals", "Signals"))
            if sig is not None and is_struct(sig):
                x = field(sig, ("values", "Values"))
            else:
                x = field(a[0], ("values", "Values"))
            if t is None or x is None:
                err("power_fftscope",
                    "time و signals.values لازم است")
            tv = vec("power_fftscope", t, "time")
            m = np.asarray(as_array(x), dtype=float)
            if m.ndim == 1:
                m = m.reshape(-1, 1)
            if "signal" in d:
                signal_idx = int(num(d, "signal", 1))
            if "input" in d:
                signal_idx = int(num(d, "input",
                                     signal_idx))
            if not 1 <= signal_idx <= m.shape[1]:
                err("power_fftscope", "signal بیرون بازه است")
            xv = m[:, signal_idx - 1]
            block_name = text_of(d.get("blockName", "")) \
                or ""
            if "fundamental" in d:
                fund = num(d, "fundamental")
            if "maxFrequency" in d:
                max_freq = num(d, "maxFrequency")
            if "startTime" in d:
                start = num(d, "startTime")
            if "cycles" in d:
                cycles = num(d, "cycles")
            signals_out = a[0].data[0][0].get("signals")
        else:
            m = np.asarray(as_array(a[0]), dtype=float)
            if m.ndim != 2 or m.shape[1] < 2:
                err("power_fftscope",
                    "ماتریس [t, x] یا ScopeData لازم است")
            tv, xv = m[:, 0], m[:, 1]
            signals_out = struct({
                "values": xv.reshape(-1, 1),
                "dimensions": sc(1.0)})
        if len(a) == 2:
            err("power_fftscope",
                "فقط ScopeData پذیرفته می‌شود")
        if tv.size != xv.size or tv.size < 4:
            err("power_fftscope", "time و values هم‌اندازه باشند")
        dt = np.diff(tv)
        if np.any(dt <= 0):
            err("power_fftscope", "زمان صعودی باشد")
        fs = 1.0 / float(np.median(dt))
        if fund is None:
            try:
                fund = estimate_f0("power_fftscope",
                                   xv, fs)
            except Exception:
                fund = 60.0
        if fund <= 0:
            err("power_fftscope", "fundamental مثبت باشد")
        if start is None:
            start = float(tv[0])
        mask = tv >= start - 1e-12
        if cycles is not None:
            if cycles <= 0:
                err("power_fftscope", "cycles مثبت باشد")
            mask &= tv < start + cycles / fund - 1e-12
        tw, xw = tv[mask], xv[mask]
        if tw.size < 4:
            err("power_fftscope", "پنجرهٔ FFT خالی است")
        if cycles is None:
            cycles = float(tw[-1] - tw[0]) * fund
        if max_freq is None:
            max_freq = min(fs / 2.0, 50.0 * fund)
        nh = int(math.floor(max_freq / fund))
        freq = fund * np.arange(nh + 1, dtype=float)
        mag = np.empty(nh + 1)
        phase = np.empty(nh + 1)
        mag[0] = abs(np.mean(xw))
        phase[0] = 0.0
        for k in range(1, nh + 1):
            g = np.sum(xw * np.exp(
                -2j * np.pi * k * fund * (tw - tw[0])))
            mag[k] = 2.0 * abs(g) / xw.size
            # sine-reference phase, degrees (guess)
            ph = math.degrees(np.angle(g)) + 90.0
            phase[k] = (ph + 180.0) % 360.0 - 180.0
        thd = 100.0 * math.sqrt(np.sum(mag[2:] ** 2)) \
            / mag[1] if nh >= 1 and mag[1] > 0 else 0.0
        return struct({
            "Type": "fftData",
            "time": tv.reshape(-1, 1),
            "signals": signals_out,
            "blockName": block_name,
            "input": sc(float(signal_idx)),
            "signal": sc(float(signal_idx)),
            "startTime": sc(float(start)),
            "cycles": sc(float(cycles)),
            "fundamental": sc(float(fund)),
            "maxFrequency": sc(float(max_freq)),
            "THDmaxFrequency": sc(math.inf),
            "THDbase": "fund",
            "freqAxis": "Hertz",
            "mag": mag.reshape(-1, 1),
            "phase": phase.reshape(-1, 1),
            "freq": freq.reshape(-1, 1),
            "THD": sc(float(thd)),
            "samplingTime": sc(1.0 / fs),
            "samplesPerCycle": sc(fs / fund),
            "DCcomponent": sc(float(np.mean(xw))),
            "magFundamental":
                sc(float(mag[1]) if nh >= 1 else 0.0),
            "Simulated": sc(1.0)})

    def sps_find_blocks(it, a):
        if len(a) != 1:
            err("spsConversionFindBlocks",
                "مدل لازم است")
        resolve("spsConversionFindBlocks", a[0])
        return CellArray([[b] for b in BLOCKS])

    def sps_conversion(it, a):
        if len(a) != 1:
            err("spsConversionAssistant", "مدل لازم است")
        obj = resolve("spsConversionAssistant", a[0])
        fields(obj)["Converted"] = sc(1.0)
        return struct({
            "Type": "conversionReport",
            "Model": fields(obj).get("Name", "circuit"),
            "ConvertedBlocks": CellArray([list(BLOCKS)]),
            "UnsupportedBlocks": CellArray([[]]),
            "FullySupported": sc(float(len(BLOCKS))),
            "PartiallySupported": sc(0.0),
            "Unsupported": sc(0.0),
            "Simulated": sc(1.0)})

    def ee_update_solver(it, a):
        if len(a) not in (1, 2):
            err("ee_updateSolver", "مدل لازم است")
        obj = resolve("ee_updateSolver", a[0])
        solver = text_arg("ee_updateSolver", a[1],
                          "solver") if len(a) == 2 \
            else "Partitioning"
        if solver not in ("Partitioning", "Continuous",
                          "Discrete"):
            err("ee_updateSolver",
                f"حل‌گر ناشناخته: {solver}")
        fields(obj)["Solver"] = solver
        pg = fields(obj).get("Powergui")
        if is_struct(pg):
            fields(pg)["Solver"] = solver
        return obj

    # ---------- generic object protocol ----------
    def class753(it, a):
        if len(a) == 1 and rec_of(a[0]) is not None:
            return "Simulink.BlockDiagram"
        return ORIG["class"](it, a)

    def isa753(it, a):
        if len(a) == 2 and rec_of(a[0]) is not None:
            t = text_of(a[1])
            if t is not None:
                return lg(t in ("Simulink.BlockDiagram",
                                "handle"))
        return ORIG["isa"](it, a)

    def isobject753(it, a):
        if len(a) == 1 and rec_of(a[0]) is not None:
            return lg(True)
        return ORIG["isobject"](it, a)

    def properties753(it, a):
        if len(a) == 1 and rec_of(a[0]) is not None:
            return CellArray([[n] for n in PROPS])
        return ORIG["properties"](it, a)

    def methods753(it, a):
        if a and rec_of(a[0]) is not None:
            return CellArray([[n] for n in METHODS])
        return ORIG["methods"](it, a)

    def get753(it, a):
        if a and rec_of(a[0]) is not None:
            d = fields(a[0])
            if len(a) == 1:
                return StructArray(PROPS, [[{
                    k: d[k] for k in PROPS}]])
            t = text_arg("get", a[1], "نام ویژگی")
            if t not in PROPS:
                err("get", f"ویژگی ناشناخته: {t}")
            return d[t]
        return ORIG["get"](it, a)

    def apply_prop(name, obj, prop, v):
        d = fields(obj)
        if prop == "Solver":
            t = text_arg(name, v, prop)
            if t not in ("Partitioning", "Continuous",
                         "Discrete"):
                err(name, f"حل‌گر ناشناخته: {t}")
            d[prop] = t
            return
        if prop == "X0":
            x0 = vec(name, v, prop)
            if x0.size != 2:
                err(name, "X0 دو حالت دارد")
            d[prop] = x0.reshape(1, 2)
            return
        x = scalar(name, v, prop)
        if prop == "R" and x < 0:
            err(name, "R نامنفی باشد")
        if prop in ("L", "C", "Frequency") and x <= 0:
            err(name, f"{prop} مثبت باشد")
        if prop in ("Customized", "Converted") \
                and x not in (0.0, 1.0):
            err(name, f"{prop} صفر یا یک باشد")
        d[prop] = sc(x)

    def set753(it, a):
        if a and rec_of(a[0]) is not None:
            if len(a) == 1:
                return CellArray(
                    [[n] for n in sorted(WRITABLE)])
            for k, v in pairs("set", a[1:]).items():
                if k not in WRITABLE:
                    err("set",
                        f"ویژگی '{k}' نوشتنی نیست")
                apply_prop("set", a[0], k, v)
            return a[0]
        return ORIG["set"](it, a)

    def isvalid753(it, a):
        if len(a) == 1 and rec_of(a[0]) is not None:
            return lg(not rec_of(a[0])["deleted"])
        return ORIG["isvalid"](it, a)

    def eq753(it, a):
        if len(a) == 2 and (rec_of(a[0]) is not None
                            or rec_of(a[1]) is not None):
            return lg(rec_of(a[0]) is not None
                      and rec_of(a[1]) is not None
                      and id_of(a[0]) == id_of(a[1]))
        return ORIG["eq"](it, a)

    def ne753(it, a):
        if len(a) == 2 and (rec_of(a[0]) is not None
                            or rec_of(a[1]) is not None):
            return lg(not (rec_of(a[0]) is not None
                           and rec_of(a[1]) is not None
                           and id_of(a[0])
                           == id_of(a[1])))
        return ORIG["ne"](it, a)

    def delete753(it, a):
        if len(a) == 1 and rec_of(a[0]) is not None:
            rec = rec_of(a[0])
            rec["deleted"] = True
            if S["models"].get(rec["name"]) == rec["id"]:
                del S["models"][rec["name"]]
            return empty()
        return ORIG["delete"](it, a)

    def copyobj753(it, a):
        if len(a) == 1 and rec_of(a[0]) is not None:
            d = fields(a[0])
            obj = make_circuit(
                d.get("Name", "circuit"),
                R=num(d, "R", 1.0), L=num(d, "L", 0.01),
                C=num(d, "C", 1e-4), Vs=num(d, "Vs", 1.0),
                freq=num(d, "Frequency", 60.0),
                register_model=False)
            nd = fields(obj)
            for k in ("X0", "SlackVoltage", "LineR",
                      "LineX", "LoadP", "LoadQ",
                      "Customized", "Converted",
                      "Solver"):
                if k in d:
                    nd[k] = copy.deepcopy(d[k])
            return obj
        return ORIG["copyobj"](it, a)

    # ---------- hooks ----------
    def assign_hook(value, prop, val):
        rec = rec_of(value)
        if rec is None:
            if PREV_ASSIGN is not None:
                return PREV_ASSIGN(value, prop, val)
            return None
        if prop in METHODS:
            err("spsCircuit",
                f"روش '{prop}' فقط‌خواندنی است")
        if prop in WRITABLE:
            apply_prop("spsCircuit", value, prop, val)
            rec["struct"] = value
            return value
        if prop in PROPS or prop in ("Type", "Id"):
            err("spsCircuit",
                f"ویژگی '{prop}' فقط‌خواندنی است")
        if PREV_ASSIGN is not None:
            return PREV_ASSIGN(value, prop, val)
        return None

    _mr._HANDLE_STRUCT_ASSIGN_HOOK = assign_hook

    def binop_hook(op, x, y):
        rx, ry = rec_of(x), rec_of(y)
        if op in ("==", "~=") and rx is not None \
                and ry is not None:
            same = id_of(x) == id_of(y)
            return lg(same if op == "==" else not same)
        if PREV_BINOP is not None:
            return PREV_BINOP(op, x, y)
        return None

    _mr._SYS_BINOP_HOOK = binop_hook

    # ---------- registration ----------
    NEW = {
        "power_fftscope": power_fftscope,
        "spsConversionFindBlocks": sps_find_blocks,
        "spsConversionAssistant": sps_conversion,
        "ee_updateSolver": ee_update_solver,
    }
    HELP_NEW = {
        "power_fftscope": (
            "FFTDATA = power_fftscope(ScopeData)\n"
            "تحلیل FFT سیگنال با mag و phase و freq و "
            "THD؛ ScopeData ساختار time و signals.values "
            "است.\n"
            "مثال: t=(0:599)'/30000;"
            " sd=struct('time',t,'signals',"
            "struct('values',10*sin(2*pi*50*t)"
            "+sin(2*pi*150*t),'dimensions',1),"
            "'fundamental',50,'maxFrequency',250);"
            " fd=power_fftscope(sd); s=fd.THD;"),
        "spsConversionFindBlocks": (
            "blocks = spsConversionFindBlocks(model)\n"
            "بلوک‌های Specialized Power Systems مدار "
            "شبیه‌سازی‌شده.\n"
            "مثال: c=power_new('sys753');"
            " b=spsConversionFindBlocks('sys753');"
            " s=numel(b);"),
        "spsConversionAssistant": (
            "report = spsConversionAssistant(model)\n"
            "گزارش تبدیل مدل SPS شبیه‌سازی‌شده به "
            "Simscape Electrical؛ گزارش HTML ساخته "
            "نمی‌شود.\n"
            "مثال: c=power_new('sys753');"
            " r=spsConversionAssistant('sys753');"
            " s=r.FullySupported;"),
        "ee_updateSolver": (
            "ee_updateSolver(model)\n"
            "تنظیم حل‌گر Partitioning روی مدار "
            "شبیه‌سازی‌شده (بازگشت مدار حدس برچسب‌خورده).\n"
            "مثال: c=power_new('sys753');"
            " c=ee_updateSolver('sys753');"
            " s=strcmp(c.Solver,'Partitioning');"),
    }
    OVERRIDES = {
        "power_new": power_new,
        "power_analyze": power_analyze,
        "power_statespace": power_statespace,
        "power_steadystate": power_steadystate,
        "power_init": power_init,
        "power_initstates": power_initstates,
        "power_loadflow": power_loadflow,
        "power_report": power_report,
        "power_customize": power_customize,
        "power_lineparam": power_lineparam,
        "power_cableparam": power_cableparam,
        "power_hysteresis": power_hysteresis,
        "ee_getHarmonics": ee_get_harmonics,
        "ee_calculateThdPercent": ee_thd,
        "ee_plotHarmonics": ee_plot_harmonics,
        "ee_getEfficiency": ee_efficiency,
        "ee_getPowerLossSummary": ee_loss_summary,
        "ee_getPowerLossTimeSeries": ee_loss_series,
        "ee_getCauerFromFoster": ee_cauer,
        "ee_generateIdealPMSMfluxData": ee_pmsm_flux,
        "ee_calculateFluxPartialDerivatives":
            ee_flux_derivs,
        "ee_getNodeDvDtSummary": ee_dvdt_summary,
        "ee_getNodeDvDtTimeSeries": ee_dvdt_series,
        "ee_getBillOfMaterials": ee_bom,
        "ee_comtradeDataset": ee_comtrade,
        "ee_importDeviceParameters": ee_import_device,
        "class": class753, "isa": isa753,
        "isobject": isobject753,
        "properties": properties753,
        "methods": methods753, "get": get753,
        "set": set753, "isvalid": isvalid753,
        "eq": eq753, "ne": ne753,
        "delete": delete753, "copyobj": copyobj753,
    }
    ARITY_FIX = {
        "power_analyze": (-1, 13),
        "power_lineparam": (-1, 1),
        "power_cableparam": (-1, 1),
        "power_hysteresis": (-1, 1),
        "ee_getEfficiency": (-1, 2),
        "ee_generateIdealPMSMfluxData": (-1, 6),
        "ee_calculateFluxPartialDerivatives": (-1, 4),
        "ee_comtradeDataset": (-1, 1),
    }
    out = {}
    for nm, fn in OVERRIDES.items():
        out[nm] = (fn, ORIG_HELP[nm],
                   ARITY_FIX.get(nm, ORIG_ARITY[nm]),
                   ORIG_CAT.get(nm, cat))
    for nm, fn in NEW.items():
        out[nm] = (fn, HELP_NEW[nm],
                   ARITY_FIX.get(nm, (-1, 1)), cat)
    return out
