# -*- coding: utf-8 -*-
"""گام ۵۱۷ — بستن نقص‌های آنتن فازینگ ۵۱۴ (D1 تا D8).

قرارداد هر نام از صفحه‌های رسمی MathWorks خوانده شد (فهرست در
compat517-fa.md). D1: class/isa/isobject برای هر ۱۸ کلاس آنتن
(الگوی گام ۵۱۳، شناسایی از مجموعهٔ فیلدها). D2: pattern و
impedance و design و show و mesh — حل‌گر MoM در کار نیست و عدد
ساختگی ساخته نمی‌شود: برای دوقطبی/تک‌قطبی نازک‌سیمی مدل
تحلیلی مستند نیروی محرکهٔ القایی (Balanis) با برچسب روشن در
راهنما، و برای بقیه خطای صریح. D3: نه سازندهٔ ماندهٔ کاتالوگ.
D4: metal و dielectric با کاتالوگ مستند (فقط نام‌هایی که سند
عددشان را داده است). D5: صورت برهنهٔ سازنده‌ها در mr.py.
D6: ناهمخوانی سند سر جایش ماند و ثبت شد. D7: بازسنجی هنگام
انتساب با نمایش struct ممکن نیست؛ پین ماند. D8: فقط قیدهای
مستند اعمال شد. نمایش زیرین همان struct گام ۵۱۴ است؛ این
ماژول پس از آن بار می‌شود و class/isa/isobject را با گرفتن
اصلشان override می‌کند.
"""
import copy


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    cat = "RF و آنتن"
    ORIG = dict(_mr.BUILTINS)

    def err(msg):
        raise EvalError(msg)

    # ---------- helpers (الگوی گام ۵۱۴) ----------
    def num_arr(v, name, what, complex_ok=False):
        if isinstance(v, np.ndarray) and v.dtype != object \
                and (complex_ok or not np.iscomplexobj(v)):
            a = np.asarray(v, dtype=complex if complex_ok
                           else float)
            if a.ndim <= 2 and a.size:
                return a
        err(f"{name}: {what} آرایهٔ عددی باشد")

    def scalar(v, name, what, positive=False, nonnegative=False,
               allow_inf=False):
        a = num_arr(v, name, what)
        if a.size != 1:
            err(f"{name}: {what} اسکالر باشد")
        x = float(a.ravel()[0])
        if not allow_inf and not np.isfinite(x):
            err(f"{name}: {what} متناهی باشد")
        if positive and not x > 0:
            err(f"{name}: {what} مثبت باشد، {x} آمد")
        if nonnegative and not x >= 0:
            err(f"{name}: {what} نامنفی باشد، {x} آمد")
        return np.array([[x]])

    def vec(v, name, what, n=None, positive=False,
            nonnegative=False):
        a = num_arr(v, name, what)
        if min(a.shape) != 1 or (n is not None and a.size != n):
            err(f"{name}: {what} بردار"
                + (f" {n} عضوی" if n else "") + " باشد")
        x = a.ravel().astype(float)
        if not np.all(np.isfinite(x)):
            err(f"{name}: {what} متناهی باشد")
        if positive and not np.all(x > 0):
            err(f"{name}: {what} مثبت باشد")
        if nonnegative and not np.all(x >= 0):
            err(f"{name}: {what} نامنفی باشد")
        return x.reshape(1, -1)

    def pass_through(v, name, what):
        t = text_of(v)
        if t is not None:
            return t
        if isinstance(v, StructArray):
            return copy.deepcopy(v)
        err(f"{name}: {what} نام یا شیء مستند باشد")

    def object_pass(v, name, what):
        if isinstance(v, StructArray) and v.size == 1:
            return copy.deepcopy(v)
        err(f"{name}: {what} شیء آنتن باشد")

    def tilt(v, name):
        a = num_arr(v, name, "Tilt")
        if min(a.shape) != 1 or not np.all(np.isfinite(a)):
            err(f"{name}: Tilt اسکالر یا بردار متناهی باشد")
        return a.astype(float).reshape(1, -1) \
            if a.size > 1 else np.array([[float(a.ravel()[0])]])

    def tilt_axis(v, name):
        t = text_of(v)
        if t is not None:
            if t.strip().lower() not in ("x", "y", "z"):
                err(f"{name}: TiltAxis 'x' یا 'y' یا 'z' باشد")
            return t.strip()
        a = num_arr(v, name, "TiltAxis")
        if a.shape not in ((1, 3), (2, 3)) \
                or not np.all(np.isfinite(a)):
            err(f"{name}: TiltAxis بردار سه‌عضوی یا ماتریس"
                " 2x3 باشد")
        return a.astype(float)

    def lumped_default():
        return StructArray(
            ["Impedance", "Frequency", "Location"],
            [[{"Impedance": np.zeros((0, 0)),
               "Frequency": np.zeros((0, 0)),
               "Location": np.array([[0.0, 0.0, 0.0]])}]])

    def make_validator(kind):
        if kind == "pos":
            return lambda n, v, w: scalar(v, n, w, positive=True)
        if kind == "pos_inf":
            return lambda n, v, w: scalar(
                v, n, w, positive=True, allow_inf=True)
        if kind == "nonneg":
            return lambda n, v, w: scalar(
                v, n, w, nonnegative=True)
        if kind == "scalar":
            return lambda n, v, w: scalar(v, n, w)
        if kind == "vec2":
            return lambda n, v, w: vec(v, n, w, n=2)
        if kind == "vec3":
            return lambda n, v, w: vec(v, n, w, n=3)
        if kind == "vec_pos":
            return lambda n, v, w: vec(v, n, w, positive=True)
        if kind == "scalar_vec_pos":
            def f(n, v, w):
                a = num_arr(v, n, w)
                if a.size == 1:
                    return scalar(v, n, w, positive=True)
                return vec(v, n, w, positive=True)
            return f
        if kind == "scalar_vec_nonneg":
            def f(n, v, w):
                a = num_arr(v, n, w)
                if a.size == 1:
                    return scalar(v, n, w, nonnegative=True)
                return vec(v, n, w, nonnegative=True)
            return f
        if kind == "scalar_vec":
            def f(n, v, w):
                a = num_arr(v, n, w)
                if a.size == 1:
                    return scalar(v, n, w)
                return vec(v, n, w)
            return f
        if kind == "int_pos":
            def f(n, v, w):
                a = scalar(v, n, w, positive=True)
                if a[0, 0] != int(a[0, 0]):
                    err(f"{n}: {w} عدد صحیح مثبت باشد")
                return a
            return f
        if kind == "int_nonneg":
            def f(n, v, w):
                a = scalar(v, n, w, nonnegative=True)
                if a[0, 0] != int(a[0, 0]):
                    err(f"{n}: {w} عدد صحیح نامنفی باشد")
                return a
            return f
        if kind == "tilt":
            return lambda n, v, w: tilt(v, n)
        if kind == "tilt_axis":
            return lambda n, v, w: tilt_axis(v, n)
        if kind == "pass":
            return lambda n, v, w: pass_through(v, n, w)
        if kind == "object":
            return lambda n, v, w: object_pass(v, n, w)
        raise AssertionError(kind)

    COMMON = [("Conductor", "PEC", "pass"),
              ("Tilt", np.array([[0.0]]), "tilt"),
              ("TiltAxis", np.array([[1.0, 0.0, 0.0]]),
               "tilt_axis"),
              ("Load", None, "pass")]

    # پیش‌فرض‌ها از سربرگ ویژگی یا مثال اجراشدهٔ صفحهٔ رسمی؛
    # monopoleTopHat.Width در سربرگ 0.1 و در مثال 0.01 است
    # (هم‌خانوادهٔ D6) و مقدار مثال گرفته شد.
    SPECS = {
        "bowtieTriangular": [
            ("Length", 0.2, "pos"), ("FlareAngle", 90.0,
                                     "scalar")],
        "vivaldi": [
            ("TaperLength", 0.243, "pos"),
            ("ApertureWidth", 0.105, "pos"),
            ("OpeningRate", 25.0, "scalar"),
            ("SlotLineWidth", 5e-04, "pos"),
            ("CavityDiameter", 0.024, "pos"),
            ("CavityToTaperSpacing", 0.023, "pos"),
            ("GroundPlaneLength", 0.3, "pos"),
            ("GroundPlaneWidth", 0.125, "pos"),
            ("FeedOffset", -0.1045, "scalar")],
        "yagiUda": [
            ("Exciter", None, "object"),
            ("NumDirectors", 3.0, "int_nonneg"),
            ("DirectorLength", 0.408, "scalar_vec_pos"),
            ("DirectorSpacing", 0.34, "scalar_vec_pos"),
            ("ReflectorLength", 0.5, "pos"),
            ("ReflectorSpacing", 0.25, "pos")],
        "horn": [
            ("FlareLength", 0.102, "pos"),
            ("FlareWidth", 0.0571, "pos"),
            ("FlareHeight", 0.0338, "pos"),
            ("Length", 0.05, "pos"), ("Width", 0.019, "pos"),
            ("Height", 0.0095, "pos"),
            ("FeedWidth", 1e-04, "pos"),
            ("FeedHeight", 0.0048, "pos"),
            ("FeedOffset", [-0.0155, 0.0], "vec2")],
        "slot": [
            ("Length", 1.0, "pos"), ("Width", 0.1, "pos"),
            ("SlotCenter", [0.0, 0.0, 0.0], "vec3"),
            ("GroundPlaneLength", 1.5, "pos"),
            ("GroundPlaneWidth", 1.5, "pos"),
            ("FeedOffset", 0.0, "scalar")],
        "dipoleFolded": [
            ("Length", 2.0, "pos"), ("Width", 0.018, "pos"),
            ("Spacing", 0.0245, "pos")],
        "invertedF": [
            ("Height", 0.014, "pos"), ("Width", 0.002, "pos"),
            ("LengthToOpenEnd", 0.031, "pos"),
            ("LengthToShortEnd", 0.006, "pos"),
            ("GroundPlaneLength", 0.1, "pos"),
            ("GroundPlaneWidth", 0.1, "pos"),
            ("FeedOffset", [0.0, 0.0], "vec2")],
        "monopoleTopHat": [
            ("Height", 1.0, "pos"), ("Width", 0.01, "pos"),
            ("GroundPlaneLength", 2.0, "pos_inf"),
            ("GroundPlaneWidth", 2.0, "pos_inf"),
            ("TopHatLength", 0.25, "pos"),
            ("TopHatWidth", 0.25, "pos"),
            ("Substrate", "Air", "pass"),
            ("FeedOffset", [0.0, 0.0], "vec2")],
    }
    for _k in SPECS:
        SPECS[_k] = SPECS[_k] + COMMON

    LINEAR_SPEC = [
        ("Element", None, "object"),
        ("NumElements", 2.0, "int_pos"),
        ("ElementSpacing", 2.0, "pos"),
        ("AmplitudeTaper", 1.0, "scalar_vec_nonneg"),
        ("PhaseShift", 0.0, "scalar_vec"),
        ("Tilt", np.array([[0.0]]), "tilt"),
        ("TiltAxis", np.array([[1.0, 0.0, 0.0]]),
         "tilt_axis")]

    def check_constraints(name, d):
        def val(f):
            return float(np.asarray(d[f], dtype=float)
                         .ravel()[0])
        if name == "bowtieTriangular":
            if not 5 < val("FlareAngle") < 175:
                err("bowtieTriangular: FlareAngle باید میان"
                    " 5 و 175 درجه باشد (مستند)")
        elif name == "dipoleFolded":
            length, w, s = (val("Length"), val("Width"),
                            val("Spacing"))
            if not length / 1001 < w < length / 20:
                err("dipoleFolded: Width باید میان"
                    " Length/1001 و Length/20 باشد (مستند)")
            if not s < length / 50:
                err("dipoleFolded: Spacing باید از Length/50"
                    " کوچک‌تر باشد (مستند)")
        elif name in ("invertedF", "monopoleTopHat"):
            h, w = val("Height"), val("Width")
            if not h / 1001 < w < h / 4:
                err(f"{name}: Width باید میان Height/1001 و"
                    " Height/4 باشد (مستند)")
        elif name == "yagiUda":
            if val("NumDirectors") > 20:
                err("yagiUda: NumDirectors حداکثر 20 باشد"
                    " (مستند)")

    def build(name, spec, a, defaults_obj):
        fields = [f for f, _, _ in spec]
        kinds = {f: k for f, _, k in spec}
        if len(a) % 2:
            err(f"{name}: آرگومان‌ها جفت نام-مقدار باشند")
        d = {}
        for f, default, kind in spec:
            if f in defaults_obj:
                d[f] = defaults_obj[f]()
            elif isinstance(default, str):
                d[f] = default
            elif isinstance(default, list):
                d[f] = np.array([default], dtype=float)
            elif isinstance(default, np.ndarray):
                d[f] = default.copy()
            else:
                d[f] = np.array([[float(default)]])
        for i in range(0, len(a), 2):
            key = text_of(a[i])
            if key is None:
                err(f"{name}: نام ویژگی رشته باشد")
            match = next((f for f in fields
                          if f.lower() == key.strip().lower()),
                         None)
            if match is None:
                err(f"{name}: ویژگی '{key}' مستند نیست؛"
                    f" ویژگی‌ها: {', '.join(fields)}")
            d[match] = make_validator(kinds[match])(
                name, a[i + 1], match)
        check_constraints(name, d)
        return StructArray(fields, [[d]])

    # سازنده‌های گام ۵۱۴ برای پیش‌فرض Exciter/Element از راه
    # خود مفسر ساخته می‌شوند تا نمایش یکی بماند.
    def make_default(src):
        return lambda: copy.deepcopy(
            _mr.run_source(src).env["__ant517"])

    def constructor(name):
        def fn(it, a):
            return build(name, SPECS[name], a,
                         {"Load": lumped_default,
                          "Exciter": make_default(
                              "__ant517=dipoleFolded();")})
        return fn

    def linear_array(it, a):
        return build("linearArray", LINEAR_SPEC, a,
                     {"Element": make_default(
                         "__ant517=dipole();")})

    # ---------- metal / dielectric (D4) ----------
    # فقط نام‌هایی که سند رسمی عددشان را داده است؛ Copper و
    # Silver و Aluminium و Iron و Foam در سند عدد کامل ندارند
    # و خطای صریح می‌گیرند، عدد ساخته نمی‌شود.
    METAL_CATALOG = {
        "pec": ("PEC", np.inf, 0.0),
        "steel": ("Steel", 6990000.0, 6.8e-04),
        "brass": ("Brass", 15900000.0, 6.8e-04),
    }
    DIELECTRIC_CATALOG = {
        "air": ("Air", 1.0, 0.0, 0.006),
        "teflon": ("Teflon", 2.1, 2e-04, 0.006),
        "fr4": ("FR4", 4.8, 0.026, 0.006),
    }

    def pairs_of(a, name, allowed):
        if len(a) % 2:
            err(f"{name}: آرگومان‌ها جفت نام-مقدار باشند")
        out = {}
        for i in range(0, len(a), 2):
            key = text_of(a[i])
            if key is None:
                err(f"{name}: نام ویژگی رشته باشد")
            match = next((f for f in allowed
                          if f.lower() == key.strip().lower()),
                         None)
            if match is None:
                err(f"{name}: ویژگی '{key}' مستند نیست؛"
                    f" ویژگی‌ها: {', '.join(allowed)}")
            out[match] = a[i + 1]
        return out

    def metal_fn(it, a):
        name = "metal"
        if len(a) == 1 and text_of(a[0]) is not None:
            key = text_of(a[0]).strip().lower()
            if key not in METAL_CATALOG:
                err("metal: فقط PEC و Steel و Brass در سند"
                    " رسمی عدد مستند دارند؛ برای مادهٔ دیگر"
                    " metal('Name',...,'Conductivity',...,"
                    "'Thickness',...) بدهید")
            nm, cond, thick = METAL_CATALOG[key]
        elif not a:
            nm, cond, thick = METAL_CATALOG["pec"]
        else:
            p = pairs_of(a, name,
                         ["Name", "Conductivity", "Thickness"])
            nm = text_of(p["Name"]) if "Name" in p else "PEC"
            if nm is None:
                err("metal: Name رشته باشد")
            cond = float(scalar(
                p["Conductivity"], name, "Conductivity",
                allow_inf=True)[0, 0]) \
                if "Conductivity" in p else np.inf
            thick = float(scalar(
                p["Thickness"], name, "Thickness",
                nonnegative=True)[0, 0]) \
                if "Thickness" in p else 0.0
            if np.isinf(cond) and thick != 0:
                err("metal: Conductivity بی‌نهایت مستلزم"
                    " Thickness صفر است (مستند)")
            if np.isfinite(cond) and cond < 1e05:
                err("metal: کمینهٔ Conductivity برابر 1e05"
                    " S/m است (مستند)")
            if thick > 1e-03:
                err("metal: سقف Thickness برابر 1e-03 متر"
                    " است (مستند)")
        return StructArray(
            ["Name", "Conductivity", "Thickness"],
            [[{"Name": nm,
               "Conductivity": np.array([[cond]]),
               "Thickness": np.array([[thick]])}]])

    def dielectric_fn(it, a):
        name = "dielectric"
        fields = ["Name", "EpsilonR", "LossTangent",
                  "Thickness"]
        if len(a) == 1 and text_of(a[0]) is not None:
            key = text_of(a[0]).strip().lower()
            if key not in DIELECTRIC_CATALOG:
                err("dielectric: فقط Air و Teflon و FR4 در"
                    " سند رسمی عدد کامل دارند؛ برای مادهٔ"
                    " دیگر dielectric('Name',...,"
                    "'EpsilonR',...,'LossTangent',...,"
                    "'Thickness',...) بدهید")
            nm, er, lt, thick = DIELECTRIC_CATALOG[key]
            d = {"Name": nm, "EpsilonR": np.array([[er]]),
                 "LossTangent": np.array([[lt]]),
                 "Thickness": np.array([[thick]])}
            return StructArray(fields, [[d]])
        if not a:
            nm, er, lt, thick = DIELECTRIC_CATALOG["air"]
            d = {"Name": nm, "EpsilonR": np.array([[er]]),
                 "LossTangent": np.array([[lt]]),
                 "Thickness": np.array([[thick]])}
            return StructArray(fields, [[d]])
        p = pairs_of(a, name, fields)
        raw_name = p.get("Name", "Air")
        if isinstance(raw_name, CellArray):
            names = [text_of(c) for row in raw_name.data
                     for c in row]
            if any(n is None for n in names):
                err("dielectric: Name سل‌آرایهٔ رشته باشد")
            nm = CellArray([[n for n in names]])
            count = len(names)
        else:
            nm = text_of(raw_name)
            if nm is None:
                err("dielectric: Name رشته یا سل‌آرایه باشد")
            count = 1
        er = vec(p["EpsilonR"], name, "EpsilonR",
                 positive=True) if "EpsilonR" in p \
            else np.array([[1.0]])
        lt = vec(p["LossTangent"], name, "LossTangent",
                 nonnegative=True) if "LossTangent" in p \
            else np.array([[0.0]])
        thick = vec(p["Thickness"], name, "Thickness",
                    positive=True) if "Thickness" in p \
            else np.array([[0.006]])
        sizes = {er.size, lt.size, thick.size, count}
        if len(sizes) != 1:
            err("dielectric: Name و EpsilonR و LossTangent و"
                " Thickness هم‌اندازه باشند (مستند چندلایه)")
        d = {"Name": nm, "EpsilonR": er, "LossTangent": lt,
             "Thickness": thick}
        return StructArray(fields, [[d]])

    # ---------- هویت کلاس (D1) ----------
    COMMON_FIELDS = {"Conductor", "Tilt", "TiltAxis", "Load"}
    CLASS_FIELDS = {
        "dipole": {"Length", "Width", "FeedOffset"},
        "monopole": {"Height", "Width", "GroundPlaneLength",
                     "GroundPlaneWidth", "FeedOffset"},
        "monopoleCylindrical": {
            "Height", "Radius", "GroundPlaneLength",
            "GroundPlaneWidth", "FeedOffset", "ClosedEnd"},
        "dipoleMeander": {"Width", "ArmLength",
                          "NotchLength", "NotchWidth"},
        "helix": {"Radius", "Width", "Turns", "Spacing",
                  "WindingDirection", "FeedStubHeight",
                  "GroundPlaneRadius"},
        "spiralArchimedean": {"NumArms", "Turns",
                              "InnerRadius", "OuterRadius",
                              "WindingDirection"},
        "patchMicrostrip": {
            "Length", "Width", "Height", "Substrate",
            "GroundPlaneLength", "GroundPlaneWidth",
            "PatchCenterOffset", "FeedOffset"},
        "bowtieTriangular": {"Length", "FlareAngle"},
        "vivaldi": {"TaperLength", "ApertureWidth",
                    "OpeningRate", "SlotLineWidth",
                    "CavityDiameter", "CavityToTaperSpacing",
                    "GroundPlaneLength", "GroundPlaneWidth",
                    "FeedOffset"},
        "yagiUda": {"Exciter", "NumDirectors",
                    "DirectorLength", "DirectorSpacing",
                    "ReflectorLength", "ReflectorSpacing"},
        "horn": {"FlareLength", "FlareWidth", "FlareHeight",
                 "Length", "Width", "Height", "FeedWidth",
                 "FeedHeight", "FeedOffset"},
        "slot": {"Length", "Width", "SlotCenter",
                 "GroundPlaneLength", "GroundPlaneWidth",
                 "FeedOffset"},
        "dipoleFolded": {"Length", "Width", "Spacing"},
        "invertedF": {"Height", "Width", "LengthToOpenEnd",
                      "LengthToShortEnd",
                      "GroundPlaneLength",
                      "GroundPlaneWidth", "FeedOffset"},
        "monopoleTopHat": {
            "Height", "Width", "GroundPlaneLength",
            "GroundPlaneWidth", "TopHatLength",
            "TopHatWidth", "Substrate", "FeedOffset"},
    }
    CLASS_FIELDS = {k: v | COMMON_FIELDS
                    for k, v in CLASS_FIELDS.items()}
    CLASS_FIELDS["linearArray"] = {
        "Element", "NumElements", "ElementSpacing",
        "AmplitudeTaper", "PhaseShift", "Tilt", "TiltAxis"}
    CLASS_FIELDS["lumpedElement"] = {
        "Impedance", "Frequency", "Location"}
    CLASS_FIELDS["metal"] = {"Name", "Conductivity",
                             "Thickness"}
    CLASS_FIELDS["dielectric"] = {
        "Name", "EpsilonR", "LossTangent", "Thickness"}
    FIELDSET_TO_CLASS = {frozenset(v): k
                         for k, v in CLASS_FIELDS.items()}

    def object_class(v):
        if not isinstance(v, StructArray) or v.size == 0:
            return None
        return FIELDSET_TO_CLASS.get(frozenset(v.fields))

    def class517(it, a):
        if a:
            oc = object_class(a[0])
            if oc:
                return oc
        return ORIG["class"](it, a)

    def isa517(it, a):
        if len(a) == 2:
            oc = object_class(a[0])
            name = text_of(a[1])
            if oc and name is not None:
                return np.array([[name.strip() == oc]],
                                dtype=bool)
        return ORIG["isa"](it, a)

    def isobject517(it, a):
        if a and object_class(a[0]):
            return np.array([[True]], dtype=bool)
        return ORIG["isobject"](it, a)

    # ---------- مدل تحلیلی (D2) ----------
    # نیروی محرکهٔ القایی Balanis برای سیم نازک با جریان
    # سینوسی؛ لنگر: دوقطبی نیم‌موج 73.08+42.52j اهم و
    # دایرکتیویتی 1.641 (2.15 dBi). شعاع معادل نوار w/4 است
    # (همان strip2cylinder مستند). PEC بی‌تلفات، پس
    # gain = directivity. بیرون از این سه کلاس خطای صریح.
    C_LIGHT = 299792458.0
    ETA0 = 376.730313668
    EULER = 0.5772156649015329

    def analytic(ant, fname):
        oc = object_class(ant)
        if oc not in ("dipole", "monopole",
                      "monopoleCylindrical"):
            err(f"{fname}: مدل تحلیلی فقط برای dipole و"
                " monopole و monopoleCylindrical هست؛"
                f" برای {oc or 'این ورودی'} حل‌گر MoM لازم"
                " است و در تراز نیست، عدد ساخته نمی‌شود")
        d = ant.data[0][0]
        cond = d["Conductor"]
        pec = (isinstance(cond, str)
               and cond.strip().upper() == "PEC") or (
            object_class(cond) == "metal"
            and np.isinf(float(np.asarray(
                cond.data[0][0]["Conductivity"],
                dtype=float).ravel()[0])))
        if not pec:
            err(f"{fname}: مدل تحلیلی فقط رسانای PEC"
                " بی‌تلفات را می‌پذیرد")
        load = d["Load"]
        if isinstance(load, StructArray) and np.asarray(
                load.data[0][0]["Impedance"]).size:
            err(f"{fname}: مدل تحلیلی بار فشرده را"
                " نمی‌پذیرد")
        if oc == "dipole":
            if float(np.asarray(d["FeedOffset"], dtype=float)
                     .ravel()[0]) != 0:
                err(f"{fname}: مدل تحلیلی فقط دوقطبی"
                    " مرکزتغذیه را می‌پذیرد")
            length = float(np.asarray(d["Length"], dtype=float)
                           .ravel()[0])
            radius = float(np.asarray(d["Width"], dtype=float)
                           .ravel()[0]) / 4
            return oc, length, radius, 1.0
        height = float(np.asarray(d["Height"], dtype=float)
                       .ravel()[0])
        if oc == "monopole":
            radius = float(np.asarray(d["Width"], dtype=float)
                           .ravel()[0]) / 4
        else:
            radius = float(np.asarray(d["Radius"], dtype=float)
                           .ravel()[0])
        return oc, 2 * height, radius, 0.5

    def dipole_z(length, radius, freq):
        from scipy.special import sici
        lam = C_LIGHT / freq
        k = 2 * np.pi / lam
        kl = k * length
        si = lambda x: sici(x)[0]
        ci = lambda x: sici(x)[1]
        rm = ETA0 / (2 * np.pi) * (
            EULER + np.log(kl) - ci(kl)
            + 0.5 * np.sin(kl) * (si(2 * kl) - 2 * si(kl))
            + 0.5 * np.cos(kl) * (EULER + np.log(kl / 2)
                                  + ci(2 * kl) - 2 * ci(kl)))
        xm = ETA0 / (4 * np.pi) * (
            2 * si(kl)
            + np.cos(kl) * (2 * si(kl) - si(2 * kl))
            - np.sin(kl) * (2 * ci(kl) - ci(2 * kl)
                            - ci(2 * k * radius ** 2
                                 / length)))
        return (rm + 1j * xm) / np.sin(kl / 2) ** 2

    def freq_vec(v, fname):
        return vec(v, fname, "frequency", positive=True)

    def impedance_fn(it, a):
        if len(a) != 2:
            err("impedance: impedance(ant,freq) می‌خواهد")
        oc, length, radius, scale = analytic(a[0], "impedance")
        freqs = freq_vec(a[1], "impedance").ravel()
        z = np.array([scale * dipole_z(length, radius, f)
                      for f in freqs], dtype=complex)
        return z.reshape(1, -1)

    def directivity_db(oc, length, freq, el_deg):
        lam = C_LIGHT / freq
        kl = 2 * np.pi * length / lam
        theta = np.deg2rad(90.0 - np.asarray(el_deg,
                                             dtype=float))

        def f(th):
            return np.where(
                np.abs(np.sin(th)) < 1e-12, 0.0,
                (np.cos(kl / 2 * np.cos(th))
                 - np.cos(kl / 2))
                / np.where(np.abs(np.sin(th)) < 1e-12, 1.0,
                           np.sin(th)))
        grid = np.linspace(1e-6, np.pi - 1e-6, 4001)
        power = f(grid) ** 2
        if oc == "dipole":
            total = (getattr(np, "trapezoid", None) or np.trapz)(power * np.sin(grid), grid)
            dmax = 2 * np.max(power) / total
            d = 2 * f(theta) ** 2 / total
        else:
            upper = grid <= np.pi / 2
            total = (getattr(np, "trapezoid", None) or np.trapz)(power[upper]
                             * np.sin(grid[upper]),
                             grid[upper])
            dmax = 2 * np.max(power[upper]) / total
            d = np.where(theta <= np.pi / 2,
                         2 * f(theta) ** 2 / total, 0.0)
        with np.errstate(divide="ignore"):
            return 10 * np.log10(np.maximum(d, 1e-30)), \
                10 * np.log10(dmax)

    def pattern_fn(it, a):
        if len(a) not in (2, 4):
            err("pattern: pattern(ant,freq) یا"
                " pattern(ant,freq,az,el) می‌خواهد")
        oc, length, radius, scale = analytic(a[0], "pattern")
        freq = float(freq_vec(a[1], "pattern").ravel()[0]) \
            if np.asarray(a[1]).size == 1 else None
        if freq is None:
            err("pattern: freq اسکالر باشد")
        if len(a) == 4:
            az = num_arr(a[2], "pattern", "az")
            el = num_arr(a[3], "pattern", "el")
            if az.shape != el.shape and az.size != 1 \
                    and el.size != 1:
                err("pattern: az و el هم‌اندازه باشند")
            d_db, _ = directivity_db(
                oc, length, freq,
                np.broadcast_to(el.astype(float),
                                np.broadcast_shapes(
                                    az.shape, el.shape)))
            return np.asarray(d_db, dtype=float)
        els = np.arange(-90.0, 91.0, 10.0)
        d_db, dmax = directivity_db(oc, length, freq, els)
        print(f"pattern {oc} f={freq:g} Hz — مدل تحلیلی"
              " سیم نازک (نه MoM)؛ دایرکتیویتی dBi")
        for el, val in zip(els, d_db):
            bar = "#" * max(0, int(round((val + 30) / 2)))
            print(f"  el={el:6.1f}  {val:8.2f}  {bar}")
        print(f"  max directivity = {dmax:.2f} dBi")
        return np.zeros((0, 0))

    # فرکانس کاتالوگ پیش‌فرض هر کلاس (صفحهٔ کاتالوگ رسمی
    # R2023a)؛ design مقیاس هندسی یکنواخت است و برچسبش در
    # راهنما روشن است. تحمل مستند design ده تا پانزده درصد.
    CATALOG_FREQ = {
        "dipole": 75e6, "monopole": 75e6,
        "monopoleCylindrical": 70e6, "dipoleMeander": 200e6,
        "helix": 2e9, "spiralArchimedean": 5e9,
        "patchMicrostrip": 1.67e9, "bowtieTriangular": 410e6,
        "vivaldi": 3.2e9, "yagiUda": 300e6, "horn": 15e9,
        "slot": 130e6, "dipoleFolded": 70.5e6,
        "invertedF": 1.7e9, "monopoleTopHat": 75e6,
    }
    LENGTH_FIELDS = {
        "Length", "Width", "Height", "Radius", "Spacing",
        "FeedOffset", "GroundPlaneLength",
        "GroundPlaneWidth", "ArmLength", "NotchLength",
        "NotchWidth", "Turns", "FeedStubHeight",
        "GroundPlaneRadius", "InnerRadius", "OuterRadius",
        "PatchCenterOffset", "TaperLength", "ApertureWidth",
        "SlotLineWidth", "CavityDiameter",
        "CavityToTaperSpacing", "DirectorLength",
        "DirectorSpacing", "ReflectorLength",
        "ReflectorSpacing", "FlareLength", "FlareWidth",
        "FlareHeight", "FeedWidth", "FeedHeight",
        "SlotCenter", "LengthToOpenEnd", "LengthToShortEnd",
        "TopHatLength", "TopHatWidth",
    }

    def scale_ant(ant, factor):
        out = copy.deepcopy(ant)
        oc = object_class(out)
        d = out.data[0][0]
        for f in list(d):
            if f in ("Turns",):
                continue
            if f in LENGTH_FIELDS and isinstance(
                    d[f], np.ndarray) \
                    and np.all(np.isfinite(d[f])):
                d[f] = d[f] * factor
        if oc == "yagiUda" and isinstance(
                d.get("Exciter"), StructArray):
            d["Exciter"] = scale_ant(d["Exciter"], factor)
        return out

    def design_fn(it, a):
        if len(a) not in (2, 3):
            err("design: design(ant,freq) یا"
                " design(array,freq,element) می‌خواهد")
        freq = float(freq_vec(a[1], "design").ravel()[0]) \
            if np.asarray(a[1]).size == 1 else None
        if freq is None:
            err("design: freq اسکالر مثبت باشد")
        oc = object_class(a[0])
        if oc == "linearArray":
            out = copy.deepcopy(a[0])
            d = out.data[0][0]
            element = a[2] if len(a) == 3 else d["Element"]
            d["Element"] = design_fn(it, [element,
                                          np.array([[freq]])])
            d["ElementSpacing"] = np.array(
                [[C_LIGHT / freq / 2]])
            return out
        if oc not in CATALOG_FREQ:
            err("design: برای این ورودی نمونهٔ کاتالوگ"
                " مستند نیست")
        if len(a) == 3:
            err("design: آرگومان سوم فقط برای آرایه است")
        return scale_ant(a[0], CATALOG_FREQ[oc] / freq)

    def show_fn(it, a):
        if len(a) != 1:
            err("show: show(ant) می‌خواهد")
        oc = object_class(a[0])
        if oc is None:
            err("show: ورودی شیء آنتن مستند باشد")
        d = a[0].data[0][0]
        print(f"{oc} with properties:")
        for f in a[0].fields:
            v = d[f]
            sub = object_class(v)
            if sub:
                text = f"[1x1 {sub}]"
            elif isinstance(v, np.ndarray):
                text = np.array2string(
                    v, precision=6, suppress_small=False)
            else:
                text = repr(v)
            print(f"  {f}: {text}")
        return np.zeros((0, 0))

    def mesh_fn(it, a):
        if len(a) != 1:
            err("mesh: mesh(ant) می‌خواهد")
        oc = object_class(a[0])
        if oc is None:
            err("mesh: ورودی شیء آنتن مستند باشد")
        if it._nout_stack and it._nout_stack[-1] >= 1:
            err("mesh: ساختار مش MoM در تراز نیست و شمار"
                " مثلث/پایه ساخته نمی‌شود")
        print(f"mesh {oc}: مش MoM در تراز نیست؛ نمایش"
              " هندسه با show(ant) است")
        return np.zeros((0, 0))

    S = {}

    def add(name, fn, help_text, arity):
        S[name] = (fn, help_text, arity, cat)

    HELP = {
        "bowtieTriangular": (
            "ant = bowtieTriangular('Length',L,"
            "'FlareAngle',a)\nپاپیونی مثلثی؛ پیش‌فرض"
            " Length=0.2 و FlareAngle=90 و 5<a<175.\n"
            "مثال: ant = bowtieTriangular('Length',0.1);"
            " L = ant.Length"),
        "vivaldi": (
            "ant = vivaldi('TaperLength',L,"
            "'ApertureWidth',W)\nویوالدی؛ پیش‌فرض"
            " TaperLength=0.243 و ApertureWidth=0.105 و"
            " OpeningRate=25.\n"
            "مثال: ant = vivaldi('OpeningRate',0);"
            " r = ant.OpeningRate"),
        "yagiUda": (
            "ant = yagiUda('NumDirectors',n)\nیاگی-اودا؛"
            " پیش‌فرض Exciter=dipoleFolded و NumDirectors=3"
            " و DirectorLength=0.408 و DirectorSpacing=0.34"
            " و ReflectorLength=0.5 و ReflectorSpacing=0.25"
            " و n<=20.\n"
            "مثال: ant = yagiUda('NumDirectors',13);"
            " n = ant.NumDirectors"),
        "linearArray": (
            "arr = linearArray('NumElements',n,"
            "'ElementSpacing',d)\nآرایهٔ خطی؛ پیش‌فرض"
            " Element=dipole و NumElements=2 و"
            " ElementSpacing=2 و AmplitudeTaper=1 و"
            " PhaseShift=0.\n"
            "مثال: arr = linearArray('NumElements',8);"
            " n = arr.NumElements"),
        "horn": (
            "ant = horn('FlareLength',L,'FlareWidth',W)\n"
            "شیپوری مستطیلی؛ پیش‌فرض FlareLength=0.102 و"
            " FlareWidth=0.0571 و FlareHeight=0.0338.\n"
            "مثال: ant = horn('Length',0.06);"
            " L = ant.Length"),
        "slot": (
            "ant = slot('Length',L,'Width',W)\nشکافی"
            " مستطیلی؛ پیش‌فرض Length=1 و Width=0.1 و"
            " SlotCenter=[0 0 0] و صفحهٔ 1.5x1.5.\n"
            "مثال: ant = slot('Length',1,'Width',0.1);"
            " L = ant.Length"),
        "dipoleFolded": (
            "ant = dipoleFolded('Length',L,'Width',W,"
            "'Spacing',s)\nدوقطبی تاخورده؛ پیش‌فرض Length=2"
            " و Width=0.018 و Spacing=0.0245 و"
            " Length/1001<Width<Length/20 و"
            " Spacing<Length/50.\n"
            "مثال: ant = dipoleFolded('Length',1,"
            "'Width',0.01,'Spacing',0.015); L = ant.Length"),
        "invertedF": (
            "ant = invertedF('Height',H)\nF وارونه؛"
            " پیش‌فرض Height=0.014 و Width=0.002 و"
            " LengthToOpenEnd=0.031 و LengthToShortEnd=0.006"
            " و صفحهٔ 0.1x0.1 و Height/1001<Width<Height/4.\n"
            "مثال: ant = invertedF('Height',14e-3,"
            "'GroundPlaneLength',200e-3,"
            "'GroundPlaneWidth',200e-3); H = ant.Height"),
        "monopoleTopHat": (
            "ant = monopoleTopHat('Height',H)\nتک‌قطبی"
            " کلاه‌دار؛ پیش‌فرض Height=1 و Width=0.01 و"
            " صفحهٔ 2x2 و TopHatLength=0.25 و"
            " TopHatWidth=0.25.\n"
            "مثال: ant = monopoleTopHat('Height',0.5,"
            "'Width',0.005); H = ant.Height"),
        "metal": (
            "m = metal(material) یا metal('Name',n,"
            "'Conductivity',s,'Thickness',t)\nرسانای آنتن؛"
            " پیش‌فرض PEC با Conductivity=Inf و Thickness=0؛"
            " کاتالوگ مستند: PEC و Steel و Brass.\n"
            "مثال: m = metal('Steel'); s = m.Conductivity"),
        "dielectric": (
            "d = dielectric(material) یا dielectric('Name',n,"
            "'EpsilonR',e,'LossTangent',l,'Thickness',t)\n"
            "زیرلایه؛ پیش‌فرض Air با EpsilonR=1 و"
            " LossTangent=0 و Thickness=0.006؛ کاتالوگ"
            " مستند: Air و Teflon و FR4؛ چندلایه با"
            " سل‌آرایهٔ نام و بردارهای هم‌اندازه.\n"
            "مثال: d = dielectric('FR4'); e = d.EpsilonR"),
        "pattern": (
            "pattern(ant,freq) یا d = pattern(ant,freq,az,el)\n"
            "الگوی تشعشع؛ مدل تحلیلی سیم نازک برای dipole و"
            " monopole و monopoleCylindrical (نه MoM)؛"
            " خروجی دایرکتیویتی dBi است و برای بقیه خطای"
            " صریح.\n"
            "مثال: d = pattern(dipole(),75e6,0,0)"),
        "impedance": (
            "z = impedance(ant,freq)\nامپدانس ورودی؛ مدل"
            " تحلیلی نیروی محرکهٔ القایی برای dipole و"
            " monopole و monopoleCylindrical (نه MoM)؛"
            " برای بقیه خطای صریح.\n"
            "مثال: z = impedance(dipole(),75e6)"),
        "design": (
            "ant2 = design(ant,freq)\nطراحی نمونهٔ کاتالوگ"
            " برای تشدید پیرامون freq با مقیاس هندسی"
            " یکنواخت از فرکانس کاتالوگ پیش‌فرض (تقریب؛"
            " تحمل مستند 10 تا 15 درصد)؛ آرایهٔ خطی"
            " ElementSpacing=lambda/2 می‌گیرد.\n"
            "مثال: ant2 = design(dipole(),100e6);"
            " L = ant2.Length"),
        "show": (
            "show(ant)\nنمایش کلاس و ویژگی‌های آنتن به"
            " صورت متن.\n"
            "مثال: show(dipole())"),
        "mesh": (
            "mesh(ant)\nمش MoM در تراز نیست؛ بدون خروجی"
            " یادداشت صریح چاپ می‌شود و با خروجی خطای"
            " صریح، شمار مثلث ساخته نمی‌شود.\n"
            "مثال: mesh(dipole())"),
    }
    for nm in ("bowtieTriangular", "vivaldi", "yagiUda",
               "horn", "slot", "dipoleFolded", "invertedF",
               "monopoleTopHat"):
        add(nm, constructor(nm), HELP[nm], (24, 1))
    add("linearArray", linear_array, HELP["linearArray"],
        (14, 1))
    add("metal", metal_fn, HELP["metal"], (6, 1))
    add("dielectric", dielectric_fn, HELP["dielectric"],
        (8, 1))
    add("pattern", pattern_fn, HELP["pattern"], (4, 1))
    add("impedance", impedance_fn, HELP["impedance"], (2, 1))
    add("design", design_fn, HELP["design"], (3, 1))
    add("show", show_fn, HELP["show"], (1, 1))
    add("mesh", mesh_fn, HELP["mesh"], (1, 1))
    # D1: override با راهنمای اصل
    for nm, fn in (("class", class517), ("isa", isa517),
                   ("isobject", isobject517)):
        add(nm, fn, _mr.BUILTIN_HELP[nm],
            _mr.BUILTIN_ARITY[nm])
    return S
