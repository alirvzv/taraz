"""گام ۴۹۷ (Lane 1) — بستن/داوری نقص‌های D1 تا D8 در fuzz494-fa.md.

سند هر حکم صفحه‌های رسمی MathWorks خوانده‌شده در ۲۰۲۶-۱۲-۲۶ است:
acotd و acot و Performing Fixed-Point Arithmetic و fimath و
quantizer و quantize و range و fipref و Data Type Override و
removeglobalfimathpref و numerictype و fi properties و
storedInteger و فهرست تابع‌های Fixed-Point Designer. ثبت خودکار
ext_compat است؛ پس از ext_fuzz494 و ext_compat493 بار می‌شود،
نام‌های اشغال و سازنده‌ها را با dispatch بازنویسی می‌کند و
هوک‌های عملگر و انتساب موجود mr.py را زنجیره‌ای می‌کند.

حکم‌ها: D1 بسته شد (double و eps و range و num2hex و hex2num و
realmax و realmin و cast و rescale روی fi و quantizer).
D2 نیمه‌بسته (class و isa و size و ترانهاده و انتساب ویژگی با
بازکوانتیزه؛ شیء ساختار-پشتوانه با FixedKind است و اندیس‌گذاری
عنصری و الحاق fi نیست). D3 نیمه‌بسته (جمع و تفریق و ضرب و
مقایسه و منفی یکانی و abs با قواعد FullPrecision و KeepLSB و
KeepMSB و SpecifyPrecision و CastBeforeSum و سقف‌های fimath؛
تقسیم و توان و مقیاس شیب-بایاس در حساب و sum و ماتریس‌ضرب
ناسازگار خطای نام‌دار است). D4 بسته شد (حالت quantizer درجا
به‌روز می‌شود، مقدار آغازین Max برابر ‎-realmax و Min برابر
realmax مستند است و reset و resetlog و maxlog و minlog و
noverflows و nunderflows و noperations هست؛ بیشینه پس از
کوانتیزه ثبت می‌شود چنان‌که مثال رسمی می‌گوید). D5 نیمه‌بسته
(numerictype از نوع double و single و boolean و scaled-double
و fi روی آن‌ها ساخته می‌شود؛ فیلدهای Data و StoredInteger و
FixedKind و HasLocalFimath می‌مانند چون فازر ۴۹۴ Data را
می‌سنجد و کوانتیزهٔ شناور quantizer در قرارداد فازر نامعتبر
پین شده است). D6 نیمه‌بسته (Value تمام‌دقت و data و int
مستند افزوده شد؛ ماتریس نویسه‌ای چندسطر در هسته نیست و
bin آرایه‌ای سلول ستونی می‌ماند). D7 نیمه‌بسته (globalfimath
و resetglobalfimath و removeglobalfimathpref و savefipref و
ماندگاری fipref در نشست و اثر DataTypeOverride بر سازندهٔ fi؛
ذخیره روی دیسک برای نشست بعد نیست). D8 نیمه‌بسته
(unitquantize و assignmentquantizer و exponentlength و
exponentbias و tostring ساخته شد و عدد ذخیره‌شدهٔ بیش از ۵۳
بیت در ساخت صریح و حساب با حساب گویای دقیق در bin و hex و
oct و dec و sdec و Value دقیق است؛ ورودی double ‏2^54+1 پیش
از رسیدن به fi گرد شده است، پس پین آن می‌ماند).
"""

import copy
import math
from fractions import Fraction


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    StructArray = H["StructArray"]
    StringArray = H["StringArray"]
    logical_scalar = H["logical_scalar"]
    multi_out = H["multi_out"]
    cat = "نقطهٔ ثابت"

    import mr as _mr
    ORIG_NAMES = (
        "fi", "sfi", "ufi", "fimath", "numerictype", "quantizer",
        "fipref", "quantize", "bin", "hex", "oct", "dec", "sdec",
        "num2bin", "bin2num", "num2int", "int2num",
        "storedInteger", "storedIntegerToDouble", "int", "lsb",
        "getlsb", "getmsb", "lowerbound", "upperbound",
        "setfimath", "removefimath", "isfi", "isfimath",
        "isquantizer", "isfipref", "isfimathlocal", "issigned",
        "isfixed", "isscalingbinarypoint", "isslopebiasscaled",
        "wordlength", "fractionlength", "double", "single",
        "logical", "eps", "range", "num2hex", "hex2num",
        "realmax", "realmin", "cast", "rescale", "class", "isa",
        "abs", "size", "numel", "length", "ndims", "isempty",
        "reset")
    ORIG = {n: _mr.BUILTINS[n] for n in ORIG_NAMES
            if n in _mr.BUILTINS}
    ORIG_HELP = {n: _mr.BUILTIN_HELP.get(n, "") for n in ORIG}
    ORIG_ARITY = {n: _mr.BUILTIN_ARITY.get(n, (-1, 1))
                  for n in ORIG}
    PREV_BINOP = getattr(_mr, "_SYS_BINOP_HOOK", None)
    PREV_UNOP = getattr(_mr, "_SYS_UNOP_HOOK", None)
    PREV_ASSIGN = getattr(_mr, "_HANDLE_STRUCT_ASSIGN_HOOK",
                          None)

    STATE = {"global_fm": None, "pref": None,
             "saved_pref": None, "saved_global": None}
    REALMAX = 1.7976931348623157e308

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def struct(d):
        return StructArray(list(d.keys()), [[dict(d)]])

    def num(x):
        return np.array([[float(x)]])

    def kind(v):
        if isinstance(v, StructArray) and v.shape == (1, 1):
            return v.data[0][0].get("FixedKind")
        return None

    def ddict(v):
        return v.data[0][0]

    def fscalar(v):
        return float(np.asarray(v, dtype=float).ravel()[0])

    def mat(name, v, what="ورودی"):
        if text_of(v) is not None or isinstance(
                v, (CellArray, StructArray, StringArray)):
            err(name, f"{what} ماتریس عددی است")
        try:
            a = np.asarray(as_array(v))
        except Exception:
            err(name, f"{what} ماتریس عددی است")
        if a.dtype == object:
            err(name, f"{what} ماتریس عددی است")
        a = a.astype(complex) if np.iscomplexobj(a) \
            else a.astype(float)
        if a.ndim == 0:
            a = a.reshape(1, 1)
        if a.ndim != 2:
            err(name, f"{what} ماتریس عددی است")
        return a

    def scalar(name, v, what):
        a = mat(name, v, what)
        if a.size != 1 or np.iscomplexobj(a) and a.imag.any():
            err(name, f"{what} اسکالر حقیقی است")
        return float(np.real(a.ravel()[0]))

    def text(name, v, what):
        t = text_of(v)
        if t is None:
            err(name, f"{what} متن است")
        return t

    def clone_struct(v):
        return struct(copy.deepcopy(ddict(v)))

    # ---------- exact quantization core ----------
    ROUND_ALIASES = {
        "nearest": "nearest", "ceiling": "ceiling",
        "ceil": "ceiling", "convergent": "convergent",
        "zero": "zero", "fix": "zero", "floor": "floor",
        "round": "round"}

    def round_frac(t, mode):
        fl = math.floor(t)
        frac = t - fl
        if mode == "floor":
            return fl
        if mode == "ceiling":
            return fl if frac == 0 else fl + 1
        if mode == "zero":
            return fl if t >= 0 or frac == 0 else fl + 1
        if mode == "nearest":
            return fl + 1 if frac >= Fraction(1, 2) else fl
        if mode == "round":
            if frac > Fraction(1, 2):
                return fl + 1
            if frac < Fraction(1, 2):
                return fl
            return fl + 1 if t >= 0 else fl
        # convergent
        if frac > Fraction(1, 2):
            return fl + 1
        if frac < Fraction(1, 2):
            return fl
        return fl if fl % 2 == 0 else fl + 1

    def stored_range(signed, w):
        if signed:
            return -(2 ** (w - 1)), 2 ** (w - 1) - 1
        return 0, 2 ** w - 1

    def quantize_exact(value, signed, w, slope, bias, rounding,
                       overflow):
        """Fraction real-world value -> exact stored int."""
        lo, hi = stored_range(signed, w)
        if value is None:  # NaN
            return 0
        if value == math.inf or value == -math.inf:
            if overflow == "wrap":
                return 0
            return hi if value > 0 else lo
        s = round_frac((value - bias) / slope, rounding)
        if overflow == "wrap":
            return lo + (s - lo) % (2 ** w)
        return min(max(s, lo), hi)

    def frac_of(x):
        x = float(x)
        if math.isnan(x):
            return None
        if math.isinf(x):
            return math.inf if x > 0 else -math.inf
        return Fraction(x)

    def frac_decimal(fr):
        """Exact decimal string of a Fraction (power-of-two
        denominators terminate; others fall back to repr)."""
        if fr.denominator == 1:
            return str(fr.numerator)
        den, twos, fives = fr.denominator, 0, 0
        while den % 2 == 0:
            den //= 2
            twos += 1
        while den % 5 == 0:
            den //= 5
            fives += 1
        if den != 1:
            return repr(float(fr))
        scale = max(twos, fives)
        scaled = fr * (10 ** scale)
        digits = str(abs(scaled.numerator)).rjust(scale + 1, "0")
        out = digits[:-scale] + "." + digits[-scale:]
        return ("-" if fr < 0 else "") + out.rstrip("0").rstrip(".")

    def fm_rounding(fm):
        return ROUND_ALIASES[fm["RoundingMethod"].lower()]

    def fm_overflow(fm):
        return fm["OverflowAction"].lower()

    def factory_fm():
        return copy.deepcopy(ddict(ORIG["fimath"](None, [])))

    def current_fm():
        if STATE["global_fm"] is not None:
            return copy.deepcopy(STATE["global_fm"])
        return factory_fm()

    def nt_params(d):
        """(signed, w, scaling, f, slope, bias) from nt/fi dict."""
        signed = int(fscalar(d["Signed"]))
        w = int(fscalar(d["WordLength"]))
        scaling = d["Scaling"]
        slope = fscalar(d["Slope"])
        bias = fscalar(d["Bias"])
        f = None
        if scaling == "BinaryPoint":
            f = int(fscalar(d["FractionLength"]))
        return signed, w, scaling, f, slope, bias

    def repr_fields(stored, w):
        u = stored % (2 ** w)
        return {"bin": format(u, f"0{w}b"),
                "hex": format(u, f"0{(w + 3) // 4}X"),
                "oct": format(u, f"0{(w + 2) // 3}o"),
                "dec": str(u), "sdec": str(stored)}

    def patch_fi(obj, stored_re, stored_im, fm, local):
        """Set exact stored integers and derived fields on an fi
        struct built by the step-494 constructor."""
        d = ddict(obj)
        signed, w, scaling, f, slope, bias = nt_params(d)
        slope_fr = Fraction(1, 2 ** f) if scaling == "BinaryPoint" \
            and f >= 0 else Fraction(2 ** (-f)) \
            if scaling == "BinaryPoint" else Fraction(slope)
        bias_fr = Fraction(bias)
        shape = stored_re.shape
        data = np.empty(shape, dtype=complex if stored_im
                        is not None else float)
        stored_f = np.empty(shape, dtype=data.dtype)
        for idx in np.ndindex(shape):
            s = int(stored_re[idx])
            val = slope_fr * s + bias_fr
            if stored_im is not None:
                si = int(stored_im[idx])
                val_i = slope_fr * si + bias_fr
                data[idx] = complex(float(val), float(val_i))
                stored_f[idx] = complex(s, si)
            else:
                data[idx] = float(val)
                stored_f[idx] = float(s)
        d["Data"] = data
        d["data"] = data
        d["StoredInteger"] = stored_f
        d["int"] = stored_f
        d["fimath"] = struct(copy.deepcopy(fm))
        d["HasLocalFimath"] = num(1 if local else 0)
        for k in ("RoundingMethod", "OverflowAction",
                  "ProductMode", "SumMode"):
            d[k] = fm[k]
        if shape == (1, 1) and stored_im is None:
            d.update(repr_fields(int(stored_re[0, 0]), w))
            d["Value"] = frac_decimal(
                slope_fr * int(stored_re[0, 0]) + bias_fr)
        elif stored_re.size:
            d.update(repr_fields(
                int(stored_re.ravel(order="F")[0]), w))
            d["Value"] = ""
        else:
            for k in ("bin", "hex", "oct", "dec", "sdec"):
                d[k] = ""
            d["Value"] = ""
        obj.fields = list(d.keys())
        return obj

    def make_fi_stored(stored_re, stored_im, signed, w, scaling,
                       f, slope, bias, fm, local):
        shape = stored_re.shape
        zeros = np.zeros(shape, dtype=complex if stored_im
                         is not None else float)
        if scaling == "BinaryPoint":
            args = [zeros, num(signed), num(w), num(f),
                    struct(copy.deepcopy(fm))]
        else:
            args = [zeros, num(signed), num(w), num(slope),
                    num(bias), struct(copy.deepcopy(fm))]
        obj = ORIG["fi"](None, args)
        return patch_fi(obj, stored_re, stored_im, fm, local)

    def make_fi_values(values, signed, w, scaling, f, slope,
                       bias, fm, local):
        """Quantize a numeric array into an fi, exactly."""
        values = np.asarray(values)
        if values.ndim == 0:
            values = values.reshape(1, 1)
        slope_fr = Fraction(1, 2 ** f) if scaling == "BinaryPoint" \
            and f >= 0 else Fraction(2 ** (-f)) \
            if scaling == "BinaryPoint" else Fraction(slope)
        bias_fr = Fraction(bias)
        rounding, overflow = fm_rounding(fm), fm_overflow(fm)
        stored_re = np.empty(values.shape, dtype=object)
        stored_im = np.empty(values.shape, dtype=object) \
            if np.iscomplexobj(values) else None
        for idx in np.ndindex(values.shape):
            v = values[idx]
            stored_re[idx] = quantize_exact(
                frac_of(np.real(v)), signed, w, slope_fr,
                bias_fr, rounding, overflow)
            if stored_im is not None:
                stored_im[idx] = quantize_exact(
                    frac_of(np.imag(v)), signed, w, slope_fr,
                    bias_fr, rounding, overflow)
        return make_fi_stored(stored_re, stored_im, signed, w,
                              scaling, f, slope, bias, fm, local)

    def fi_exact_values(d):
        """Exact real-world values of an fi as Fraction objects
        (pair of object arrays; imag None when real)."""
        signed, w, scaling, f, slope, bias = nt_params(d)
        slope_fr = Fraction(1, 2 ** f) if scaling == "BinaryPoint" \
            and f >= 0 else Fraction(2 ** (-f)) \
            if scaling == "BinaryPoint" else Fraction(slope)
        bias_fr = Fraction(bias)
        stored = np.asarray(d["StoredInteger"])
        # StoredInteger is a double field: exact only to 53 bits.
        # For a scalar wider fi the exact stored integer is in
        # the dec/sdec representation fields.
        if stored.shape == (1, 1) and w > 53 and \
                not np.iscomplexobj(stored) and d.get("sdec"):
            s = int(d["sdec"])
            re = np.empty((1, 1), dtype=object)
            re[0, 0] = slope_fr * s + bias_fr
            return re, None
        re = np.empty(stored.shape, dtype=object)
        im = np.empty(stored.shape, dtype=object) \
            if np.iscomplexobj(stored) else None
        for idx in np.ndindex(stored.shape):
            re[idx] = slope_fr * int(np.real(stored[idx])) + bias_fr
            if im is not None:
                im[idx] = slope_fr * int(np.imag(stored[idx])) \
                    + bias_fr
        return re, im

    def broadcast_pair(name, a_re, a_im, b_re, b_im):
        try:
            shape = np.broadcast_shapes(a_re.shape, b_re.shape)
        except ValueError:
            err(name, "ابعاد عملوندها با هم نمی‌خواند")
        def bc(x):
            return np.broadcast_to(x, shape).copy() \
                if x is not None else None
        complex_out = a_im is not None or b_im is not None
        zero = np.zeros(shape, dtype=object)
        for idx in np.ndindex(shape):
            zero[idx] = Fraction(0)
        return (bc(a_re), bc(a_im) if a_im is not None
                else (zero.copy() if complex_out else None),
                bc(b_re), bc(b_im) if b_im is not None
                else (zero.copy() if complex_out else None))

    # ---------- numerictype: float / scaled-double (D5) ----------
    FLOAT_NT = {
        "double": ("Double", "double", 64, 52),
        "single": ("Single", "single", 32, 23),
        "boolean": ("Boolean", "boolean", 1, 0),
        "half": ("Half", "half", 16, 10)}

    def make_float_nt(mode_key, signed=1, w=None, f=None,
                      scaling="BinaryPoint", slope=None, bias=0.0):
        base = ddict(ORIG["numerictype"](None, []))
        if mode_key in FLOAT_NT:
            dtm, dt, dw, df = FLOAT_NT[mode_key]
            w = dw if w is None else w
            f = df if f is None else f
        else:  # scaled double retains fixed-point scaling info
            dt = "ScaledDouble"
            dtm = "Scaled double: " + {
                "BinaryPoint": "binary point scaling",
                "SlopeBias": "slope and bias scaling",
                "Unspecified": "unspecified scaling"}[scaling]
            w = 16 if w is None else w
            f = 15 if f is None and scaling == "BinaryPoint" else f
        if scaling == "BinaryPoint" and f is not None:
            slope = 2.0 ** (-f) if abs(f) < 1000 else 0.0
            bias = 0.0
        elif slope is None:
            slope = 1.0
        fe = math.floor(math.log2(slope)) if slope > 0 else 0
        base.update({
            "DataTypeMode": dtm, "DataType": dt,
            "Signedness": "Signed" if signed else "Unsigned",
            "Signed": num(signed), "WordLength": num(w),
            "FractionLength": num(f) if f is not None
            else np.zeros((0, 0)),
            "FixedExponent": num(fe),
            "Slope": num(slope), "Bias": num(bias),
            "SlopeAdjustmentFactor": num(slope / (2.0 ** fe))
            if slope > 0 else num(1),
            "Scaling": scaling})
        return struct(base)

    def nt_is_float(d):
        return d.get("DataType") in ("double", "single",
                                     "boolean", "half",
                                     "ScaledDouble")

    def b_numerictype(it, a):
        name = "numerictype"
        if a and text_of(a[0]) is not None:
            t = text_of(a[0])
            if t in FLOAT_NT:
                if len(a) > 1:
                    err(name, "numerictype شناور ورودی اضافه "
                              "نمی‌گیرد")
                return make_float_nt(t)
            # name-value DataType / DataTypeMode forms
            opts = {}
            i = 0
            while i + 1 < len(a) and text_of(a[i]) is not None:
                opts[text_of(a[i])] = a[i + 1]
                i += 2
            dt = text_of(opts.get("DataType", "")) or ""
            dtm = text_of(opts.get("DataTypeMode", "")) or ""
            scaled = dt == "ScaledDouble" or \
                dtm.startswith("Scaled double")
            float_key = dt if dt in FLOAT_NT else \
                dtm.lower() if dtm.lower() in FLOAT_NT else None
            if scaled or float_key:
                signed = 1
                if "Signed" in opts:
                    signed = 1 if scalar(name, opts["Signed"],
                                         "Signed") else 0
                if "Signedness" in opts:
                    signed = 1 if text(name, opts["Signedness"],
                                       "Signedness") == "Signed" \
                        else 0
                w = int(scalar(name, opts["WordLength"],
                               "WordLength")) \
                    if "WordLength" in opts else None
                f = int(scalar(name, opts["FractionLength"],
                               "FractionLength")) \
                    if "FractionLength" in opts else None
                scaling = "BinaryPoint"
                slope = bias = None
                if "Slope" in opts or "Bias" in opts or \
                        "slope and bias" in dtm:
                    scaling = "SlopeBias"
                    slope = scalar(name, opts["Slope"], "Slope") \
                        if "Slope" in opts else 1.0
                    bias = scalar(name, opts["Bias"], "Bias") \
                        if "Bias" in opts else 0.0
                if scaled:
                    return make_float_nt(
                        "scaled", signed, w, f, scaling, slope,
                        bias or 0.0)
                return make_float_nt(float_key, signed, w, f)
        return ORIG[name](it, a)

    # ---------- fimath / global fimath (D7) ----------
    def fimath_apply(it, a):
        """Step-494 fimath rejects a zero fraction length, but
        the documented SpecifyPrecision example sets
        SumFractionLength 0; accept and patch it here."""
        args, zero_keys = [], []
        i = 0
        while i < len(a):
            if i + 1 < len(a) and text_of(a[i]) in (
                    "ProductFractionLength", "SumFractionLength",
                    "ProductFixedExponent", "SumFixedExponent") \
                    and text_of(a[i + 1]) is None and \
                    kind(a[i + 1]) is None and \
                    scalar("fimath", a[i + 1], text_of(a[i])) == 0:
                zero_keys.append(text_of(a[i]))
                i += 2
            else:
                args.append(a[i])
                i += 1
        obj = ORIG["fimath"](it, args)
        d = ddict(obj)
        for key in zero_keys:
            p = key.replace("FractionLength", "").replace(
                "FixedExponent", "")
            d[p + "FractionLength"] = num(0)
            d[p + "FixedExponent"] = num(0)
            saf = fscalar(d[p + "SlopeAdjustmentFactor"])
            d[p + "Slope"] = num(saf)
        return obj

    def b_fimath(it, a):
        if not a:
            return struct(current_fm())
        if kind(a[0]) in ("fi", "fimath"):
            return fimath_apply(it, a)
        if STATE["global_fm"] is not None:
            return fimath_apply(
                it, [struct(copy.deepcopy(STATE["global_fm"]))] + a)
        return fimath_apply(it, a)

    def b_globalfimath(it, a):
        name = "globalfimath"
        if not a:
            return struct(current_fm())
        if len(a) == 1 and kind(a[0]) == "fimath":
            STATE["global_fm"] = copy.deepcopy(ddict(a[0]))
            return struct(copy.deepcopy(STATE["global_fm"]))
        # name-value pairs set the global fimath properties
        fm = fimath_apply(it, [struct(current_fm())] + a)
        STATE["global_fm"] = copy.deepcopy(ddict(fm))
        return struct(copy.deepcopy(STATE["global_fm"]))

    def b_resetglobalfimath(it, a):
        if a:
            err("resetglobalfimath", "ورودی نمی‌گیرد")
        STATE["global_fm"] = None
        return struct(factory_fm())

    def b_removeglobalfimathpref(it, a):
        if a:
            err("removeglobalfimathpref", "ورودی نمی‌گیرد")
        # preference only: the current session global fimath
        # is unchanged (documented)
        STATE["saved_global"] = None
        return np.zeros((0, 0))

    # ---------- fipref session state (D7) ----------
    PREF_KEYS = ("NumberDisplay", "NumericTypeDisplay",
                 "FimathDisplay", "LoggingMode",
                 "DataTypeOverride", "DataTypeOverrideAppliesTo")

    def default_pref():
        return copy.deepcopy(ddict(ORIG["fipref"](None, [])))

    def current_pref():
        if STATE["pref"] is None:
            STATE["pref"] = default_pref()
        return STATE["pref"]

    def b_fipref(it, a):
        if not a:
            return struct(copy.deepcopy(current_pref()))
        parsed = ddict(ORIG["fipref"](it, a))
        keys = [text_of(x) for x in a if text_of(x) in PREF_KEYS]
        pref = current_pref()
        for k in keys:
            pref[k] = parsed[k]
        return struct(copy.deepcopy(pref))

    def b_savefipref(it, a):
        if a:
            err("savefipref", "ورودی نمی‌گیرد")
        STATE["saved_pref"] = copy.deepcopy(current_pref())
        return struct(copy.deepcopy(STATE["saved_pref"]))

    # ---------- fi constructor wrapper (D5/D7/D8) ----------
    def args_have_fimath(a):
        for x in a:
            if kind(x) == "fimath":
                return True
            if text_of(x) in ("fimath", "RoundingMethod",
                              "OverflowAction", "ProductMode",
                              "SumMode", "CastBeforeSum",
                              "MaxProductWordLength",
                              "MaxSumWordLength") or \
                    (text_of(x) or "").startswith(
                        ("Product", "Sum")):
                return True
        return False

    def find_float_nt(a):
        for x in a:
            if kind(x) == "numerictype" and nt_is_float(ddict(x)):
                return ddict(x)
            if kind(x) == "fi" and nt_is_float(
                    ddict(ddict(x)["numerictype"])):
                return ddict(ddict(x)["numerictype"])
        return None

    def finish_fi(obj, local=None):
        d = ddict(obj)
        if "data" not in d:
            d["data"] = d["Data"]
            d["int"] = d["StoredInteger"]
            obj.fields = list(d.keys())
        if local is not None:
            d["HasLocalFimath"] = num(1 if local else 0)
        return obj

    def exact_ctor(name, a, forced):
        """Explicit fi(v,s,w,f|slope,bias) with word length over
        53 or extreme fraction length: exact rational
        quantization (D8).  Returns None when not applicable."""
        if len(a) < 3 or kind(a[0]) == "fi":
            return None
        pos = []
        for x in a[1:]:
            if text_of(x) is not None or kind(x) is not None:
                break
            pos.append(scalar(name, x, "ورودی fi"))
        if forced is None:
            if len(pos) < 2:
                return None
            signed, nums = int(pos[0]), pos[1:]
        else:
            signed, nums = forced, pos
        if len(nums) not in (2, 3):
            return None
        w = int(nums[0])
        if len(nums) == 2:
            f = int(nums[1])
            if w <= 53 and abs(f) <= 1000:
                return None
            scaling, slope, bias = "BinaryPoint", None, 0.0
        else:
            if w <= 53:
                return None
            scaling, f = "SlopeBias", None
            slope, bias = nums[1], nums[2]
        if len(a) > 1 + len(pos):
            return None  # extra options: step-494 path
        values = mat(name, a[0], "v")
        return make_fi_values(values, signed, w, scaling, f,
                              slope, bias, current_fm(), False)

    def fi_ctor(name, forced):
        def body(it, a):
            exact = exact_ctor(name, a, forced)
            if exact is not None:
                return apply_override(name, a, exact)
            float_nt = find_float_nt(a)
            if float_nt is not None and a and \
                    kind(a[0]) != "fi":
                values = mat(name, a[0], "v")
                return make_float_fi(values, float_nt)
            local = args_have_fimath(a)
            args = list(a)
            if STATE["global_fm"] is not None and not local \
                    and args:
                args = args + ["fimath",
                               struct(copy.deepcopy(
                                   STATE["global_fm"]))]
                obj = ORIG[name](it, args)
                return apply_override(
                    name, a, finish_fi(obj, local=False))
            obj = ORIG[name](it, args)
            if STATE["global_fm"] is not None and not local \
                    and not args:
                d = ddict(obj)
                fm = current_fm()
                d["fimath"] = struct(fm)
                for k in ("RoundingMethod", "OverflowAction",
                          "ProductMode", "SumMode"):
                    d[k] = fm[k]
            return apply_override(name, a, finish_fi(obj))
        return body

    def make_float_fi(values, nt_d):
        signed, w, scaling, f, slope, bias = nt_params(nt_d)
        fm = current_fm()
        if nt_d["DataType"] == "ScaledDouble":
            obj = make_fi_values(values, signed, w, scaling, f,
                                 slope, bias, fm, False)
            d = ddict(obj)
            d["numerictype"] = struct(copy.deepcopy(nt_d))
            for k in ("DataTypeMode", "DataType"):
                d[k] = nt_d[k]
            d["Data"] = np.asarray(values, dtype=complex
                                   if np.iscomplexobj(values)
                                   else float)
            d["data"] = d["Data"]
            return obj
        # double / single / boolean fi: value stored unquantized
        # (single rounded to single precision, boolean to 0/1)
        if nt_d["DataType"] == "single":
            data = np.asarray(values).astype(np.float32) \
                .astype(complex if np.iscomplexobj(values)
                        else float)
        elif nt_d["DataType"] == "boolean":
            data = (np.asarray(values) != 0).astype(float)
        else:
            data = np.asarray(values, dtype=complex
                              if np.iscomplexobj(values) else float)
        obj = make_fi_values(np.zeros(data.shape), 1, 16,
                             "BinaryPoint", 15, None, 0.0, fm,
                             False)
        d = ddict(obj)
        d["numerictype"] = struct(copy.deepcopy(nt_d))
        for k in ("DataTypeMode", "Signedness", "Signed",
                  "WordLength", "FractionLength", "FixedExponent",
                  "Slope", "Bias", "SlopeAdjustmentFactor",
                  "Scaling", "DataType"):
            d[k] = copy.deepcopy(nt_d[k])
        d["Data"] = data
        d["data"] = data
        d["StoredInteger"] = data
        d["int"] = data
        for k in ("bin", "hex", "oct", "dec", "sdec"):
            d[k] = ""
        d["Value"] = repr(float(np.real(data.ravel()[0]))) \
            if data.size == 1 else ""
        obj.fields = list(d.keys())
        return obj

    def apply_override(name, a, obj):
        """fipref DataTypeOverride at fi construction (D7)."""
        pref = current_pref()
        mode = pref["DataTypeOverride"]
        if mode == "ForceOff" or not a or kind(a[0]) == "fi":
            return obj
        d = ddict(obj)
        is_float = nt_is_float(ddict(d["numerictype"]))
        applies = pref["DataTypeOverrideAppliesTo"]
        if applies == "Fixed-Point" and is_float:
            return obj
        if applies == "Floating-Point" and not is_float:
            return obj
        values = mat(name, a[0], "v")
        if mode == "TrueSingles":
            data = values.astype(np.float32).astype(
                complex if np.iscomplexobj(values) else float)
            d["DataTypeMode"] = "Single"
            d["DataType"] = "single"
        elif mode == "TrueDoubles":
            data = values
            d["DataTypeMode"] = "Double"
            d["DataType"] = "double"
        else:  # ScaledDoubles: scaling info retained
            data = values
            scaling = d["Scaling"]
            d["DataTypeMode"] = "Scaled double: " + {
                "BinaryPoint": "binary point scaling",
                "SlopeBias": "slope and bias scaling",
                "Unspecified": "unspecified scaling"}[scaling]
            d["DataType"] = "ScaledDouble"
        d["Data"] = data
        d["data"] = data
        nt_d = ddict(d["numerictype"])
        nt_d["DataTypeMode"] = d["DataTypeMode"]
        nt_d["DataType"] = d["DataType"]
        return obj

    def b_setfimath(it, a):
        return finish_fi(ORIG["setfimath"](it, a), local=True)

    def b_removefimath(it, a):
        obj = ORIG["removefimath"](it, a)
        if STATE["global_fm"] is not None:
            d = ddict(obj)
            d["fimath"] = struct(current_fm())
        return finish_fi(obj, local=False)

    def bound_wrap(name):
        def body(it, a):
            return finish_fi(ORIG[name](it, a))
        return body

    # ---------- quantizer state (D4) ----------
    def q_patch_state(d):
        d["Max"] = num(-REALMAX)
        d["Min"] = num(REALMAX)
        d["NOperations"] = num(0)
        d["NOverflows"] = num(0)
        d["NUnderflows"] = num(0)
        q_sync_aliases(d)
        return d

    def q_sync_aliases(d):
        d["max"] = d["Max"]
        d["min"] = d["Min"]
        d["maxlog"] = d["Max"]
        d["minlog"] = d["Min"]
        d["noverflows"] = d["NOverflows"]
        d["nunderflows"] = d["NUnderflows"]
        d["noperations"] = d["NOperations"]

    def b_quantizer(it, a):
        obj = ORIG["quantizer"](it, a)
        d = q_patch_state(ddict(obj))
        obj.fields = list(d.keys())
        return obj

    def q_params(name, v):
        if kind(v) != "quantizer":
            err(name, "quantizer لازم است")
        d = ddict(v)
        w, f = (int(x) for x in
                np.asarray(d["Format"], dtype=float).ravel())
        return d, w, f

    def q_range(d):
        """(min, max) representable values of a quantizer."""
        w, f = (int(x) for x in
                np.asarray(d["Format"], dtype=float).ravel())
        mode = d["DataMode"]
        if mode in ("fixed", "ufixed"):
            signed = 1 if mode == "fixed" else 0
            lo, hi = stored_range(signed, w)
            return lo * 2.0 ** (-f), hi * 2.0 ** (-f)
        # float / single / double: [wordlength exponentlength]
        e, m = f, w - f - 1
        bias = 2 ** (e - 1) - 1
        realmax_q = (2.0 - 2.0 ** (-m)) * \
            2.0 ** (2 ** e - 2 - bias)
        return -realmax_q, realmax_q

    def q_eps(d):
        w, f = (int(x) for x in
                np.asarray(d["Format"], dtype=float).ravel())
        if d["DataMode"] in ("fixed", "ufixed"):
            return 2.0 ** (-f)
        return 2.0 ** (-(w - f - 1))

    def quantize_with_state(name, q, x, unit=False):
        d, w, f = q_params(name, q)
        if d["DataMode"] not in ("fixed", "ufixed"):
            # float/single/double quantization stays an error:
            # the step-494 fuzz contract pins it invalid (D5)
            return ORIG["quantize"](None, [q, x])
        values = mat(name, x, "x")
        y = ORIG["quantize"](None, [q, values])
        if unit:
            # numbers within eps of +1 are held at 1-eps so the
            # result stays below +1 (documented exception;
            # exact boundary is this lane's inference)
            e = q_eps(d)
            y = np.where((values > 1.0 - e) & (values <= 1.0),
                         np.minimum(y, 1.0 - e), y)
        signed = 1 if d["DataMode"] == "fixed" else 0
        lo, hi = stored_range(signed, w)
        parts = [np.real(values)]
        yparts = [np.real(y)]
        if np.iscomplexobj(values):
            parts.append(np.imag(values))
            yparts.append(np.imag(y))
        nops = nover = nunder = 0
        for part, ypart in zip(parts, yparts):
            nops += part.size
            with np.errstate(all="ignore"):
                t = part * (2.0 ** f)
            stored = np.empty(t.shape, dtype=object)
            for idx in np.ndindex(t.shape):
                v = frac_of(t[idx])
                stored[idx] = None if v is None or \
                    v in (math.inf, -math.inf) else round_frac(
                        v, ROUND_ALIASES[d["RoundMode"]])
            for idx in np.ndindex(t.shape):
                s = stored[idx]
                if s is None:
                    if math.isinf(float(part[idx])):
                        nover += 1
                elif s < lo or s > hi:
                    nover += 1
                if part[idx] != 0 and ypart[idx] == 0:
                    nunder += 1
        if y.size:
            d["Max"] = num(max(fscalar(d["Max"]),
                               float(np.max(np.real(y)))))
            d["Min"] = num(min(fscalar(d["Min"]),
                               float(np.min(np.real(y)))))
        d["NOperations"] = num(fscalar(d["NOperations"]) + nops)
        d["NOverflows"] = num(fscalar(d["NOverflows"]) + nover)
        d["NUnderflows"] = num(fscalar(d["NUnderflows"]) + nunder)
        q_sync_aliases(d)
        q.fields = list(d.keys())
        return y

    def b_quantize(it, a):
        name = "quantize"
        if len(a) != 2:
            # quantize(x,nt,...) fi form is not built; the
            # quantizer form is quantize(q,x)
            err(name, "quantize(q,x) دو ورودی می‌خواهد")
        if kind(a[0]) != "quantizer":
            err(name, "quantize(q,x) quantizer می‌خواهد")
        return quantize_with_state(name, a[0], a[1])

    def b_unitquantize(it, a):
        if len(a) != 2 or kind(a[0]) != "quantizer":
            err("unitquantize", "unitquantize(q,x) است")
        return quantize_with_state("unitquantize", a[0], a[1],
                                   unit=True)

    def b_assignmentquantizer(it, a):
        name = "assignmentquantizer"
        if len(a) != 1 or kind(a[0]) != "fi":
            err(name, "assignmentquantizer(a) fi می‌خواهد")
        d = ddict(a[0])
        signed, w, scaling, f, slope, bias = nt_params(d)
        if scaling != "BinaryPoint" or f is None or \
                not 0 <= f <= w - 1:
            err(name, "assignmentquantizer فقط fi نقطهٔ دودویی "
                      "با FractionLength در [0,w-1] می‌گیرد")
        fm = ddict(d["fimath"])
        round_mode = {"Nearest": "nearest", "Ceiling": "ceil",
                      "Convergent": "convergent", "Zero": "fix",
                      "Floor": "floor",
                      "Round": "round"}[fm["RoundingMethod"]]
        mode = "fixed" if signed else "ufixed"
        return b_quantizer(it, [mode, round_mode,
                                fm["OverflowAction"].lower(),
                                np.array([[float(w), float(f)]])])

    def q_state_fn(name, key):
        def body(it, a):
            if len(a) != 1 or kind(a[0]) not in (
                    "quantizer", "fi"):
                err(name, f"{name}(q) quantizer می‌خواهد")
            d = ddict(a[0])
            if kind(a[0]) == "fi":
                data = np.asarray(d["Data"], dtype=float)
                if key == "Max":
                    return num(np.max(data) if data.size
                               else -REALMAX)
                return num(np.min(data) if data.size else REALMAX)
            return num(fscalar(d[key]))
        return body

    def b_reset(it, a):
        if a and kind(a[0]) == "quantizer":
            d = q_patch_state(ddict(a[0]))
            a[0].fields = list(d.keys())
            return a[0]
        if a and kind(a[0]) == "fipref":
            STATE["pref"] = default_pref()
            return struct(copy.deepcopy(STATE["pref"]))
        return ORIG["reset"](it, a)

    def b_resetlog(it, a):
        if len(a) != 1 or kind(a[0]) not in ("quantizer", "fi"):
            err("resetlog", "resetlog(q) quantizer می‌خواهد")
        if kind(a[0]) == "quantizer":
            d = q_patch_state(ddict(a[0]))
            a[0].fields = list(d.keys())
        return a[0]

    def b_exponentlength(it, a):
        if len(a) != 1 or kind(a[0]) != "quantizer":
            err("exponentlength", "exponentlength(q) است")
        d, w, f = q_params("exponentlength", a[0])
        return num(f if d["DataMode"] not in ("fixed", "ufixed")
                   else 0)

    def b_exponentbias(it, a):
        if len(a) != 1 or kind(a[0]) != "quantizer":
            err("exponentbias", "exponentbias(q) است")
        d, w, f = q_params("exponentbias", a[0])
        if d["DataMode"] in ("fixed", "ufixed"):
            return num(0)
        return num(2 ** (f - 1) - 1)

    def b_tostring(it, a):
        name = "tostring"
        if len(a) != 1 or kind(a[0]) not in (
                "fi", "fimath", "numerictype", "quantizer"):
            err(name, "tostring شیء نقطهٔ ثابت می‌خواهد")
        d = ddict(a[0])
        k = kind(a[0])
        if k == "quantizer":
            w, f = (int(x) for x in
                    np.asarray(d["Format"], dtype=float).ravel())
            if d["DataMode"] in ("fixed", "ufixed"):
                return (f"quantizer('{d['DataMode']}', "
                        f"'{d['RoundMode']}', "
                        f"'{d['OverflowMode']}', [{w} {f}])")
            return (f"quantizer('{d['DataMode']}', "
                    f"'{d['RoundMode']}', [{w} {f}])")
        if k == "fimath":
            return ("fimath('RoundingMethod',"
                    f"'{d['RoundingMethod']}',"
                    "'OverflowAction',"
                    f"'{d['OverflowAction']}',"
                    f"'ProductMode','{d['ProductMode']}',"
                    f"'SumMode','{d['SumMode']}')")
        signed, w, scaling, f, slope, bias = nt_params(d)
        if k == "numerictype":
            if scaling == "BinaryPoint":
                return f"numerictype({signed},{w},{f})"
            if scaling == "SlopeBias":
                return (f"numerictype({signed},{w},"
                        f"{slope!r},{bias!r})")
            return f"numerictype({signed},{w})"
        value = d["Value"] or repr(
            float(np.real(np.asarray(d["Data"]).ravel()[0]))) \
            if np.asarray(d["Data"]).size else ""
        if scaling == "BinaryPoint":
            return f"fi({value},{signed},{w},{f})"
        return f"fi({value},{signed},{w},{slope!r},{bias!r})"

    # ---------- occupied names dispatch (D1) ----------
    def b_double(it, a):
        if a and kind(a[0]) == "fi":
            if len(a) != 1:
                err("double", "double(a) یک ورودی می‌خواهد")
            return np.array(ddict(a[0])["Data"])
        return ORIG["double"](it, a)

    def b_single(it, a):
        if a and kind(a[0]) == "fi":
            return np.asarray(ddict(a[0])["Data"]).astype(
                np.float32)
        return ORIG["single"](it, a)

    def b_logical(it, a):
        if a and kind(a[0]) == "fi":
            return np.asarray(ddict(a[0])["Data"]) != 0
        return ORIG["logical"](it, a)

    def b_eps(it, a):
        if a and kind(a[0]) == "fi":
            return num(fscalar(ddict(a[0])["Slope"]))
        if a and kind(a[0]) == "quantizer":
            return num(q_eps(ddict(a[0])))
        return ORIG["eps"](it, a)

    def nout(it):
        stack = getattr(it, "_nout_stack", None)
        return stack[-1] if stack else 1

    def b_range(it, a):
        if a and kind(a[0]) in ("fi", "quantizer"):
            if len(a) != 1:
                err("range", "range(a) یک ورودی می‌خواهد")
            if kind(a[0]) == "quantizer":
                lo, hi = q_range(ddict(a[0]))
                if nout(it) >= 2:
                    return multi_out(it, [num(lo), num(hi)])
                return np.array([[lo, hi]])
            d = ddict(a[0])
            signed, w, scaling, f, slope, bias = nt_params(d)
            if scaling == "Unspecified":
                err("range", "مقیاس نامشخص بازه ندارد")
            lo_s, hi_s = stored_range(signed, w)
            fm = ddict(d["fimath"])
            local = bool(fscalar(d["HasLocalFimath"]))
            if nout(it) >= 2:
                return multi_out(it, [
                    make_fi_stored(
                        np.array([[lo_s]], dtype=object), None,
                        signed, w, scaling, f, slope, bias, fm,
                        local),
                    make_fi_stored(
                        np.array([[hi_s]], dtype=object), None,
                        signed, w, scaling, f, slope, bias, fm,
                        local)])
            return make_fi_stored(
                np.array([[lo_s, hi_s]], dtype=object), None,
                signed, w, scaling, f, slope, bias, fm, local)
        return ORIG["range"](it, a)

    def bounds_value(d, upper):
        signed, w, scaling, f, slope, bias = nt_params(d)
        lo, hi = stored_range(signed, w)
        return slope * (hi if upper else lo) + bias

    def b_realmax(it, a):
        if a and kind(a[0]) == "fi":
            return num(bounds_value(ddict(a[0]), True))
        if a and kind(a[0]) == "quantizer":
            return num(q_range(ddict(a[0]))[1])
        if a and kind(a[0]) == "numerictype":
            return num(bounds_value(ddict(a[0]), True))
        return ORIG["realmax"](it, a)

    def b_realmin(it, a):
        if a and kind(a[0]) in ("fi", "numerictype"):
            d = ddict(a[0])
            signed, w, scaling, f, slope, bias = nt_params(d)
            if scaling == "BinaryPoint":
                return num(slope)
            lo, hi = stored_range(signed, w)
            s = max(lo, math.floor(-bias / slope) + 1)
            return num(slope * s + bias) if s <= hi else num(0)
        if a and kind(a[0]) == "quantizer":
            d = ddict(a[0])
            if d["DataMode"] in ("fixed", "ufixed"):
                return num(q_eps(d))
            w, f = (int(x) for x in
                    np.asarray(d["Format"], dtype=float).ravel())
            return num(2.0 ** (1 - (2 ** (f - 1) - 1)))
        return ORIG["realmin"](it, a)

    def b_num2hex(it, a):
        if a and kind(a[0]) == "quantizer":
            if len(a) != 2:
                err("num2hex", "num2hex(q,x) است")
            d, w, f = q_params("num2hex", a[0])
            if d["DataMode"] not in ("fixed", "ufixed"):
                err("num2hex", "num2hex فقط quantizer ثابت "
                               "می‌گیرد")
            values = mat("num2hex", a[1], "x")
            stored = mat("num2hex",
                         ORIG["num2int"](None, [a[0], values]),
                         "x")
            rows = [format(int(s) % (2 ** w),
                           f"0{(w + 3) // 4}X")
                    for s in np.real(stored).ravel(order="F")]
            if len(rows) == 1:
                return rows[0]
            return CellArray([[r] for r in rows])
        return ORIG["num2hex"](it, a)

    def b_hex2num(it, a):
        if a and kind(a[0]) == "quantizer":
            if len(a) != 2:
                err("hex2num", "hex2num(q,h) است")
            d, w, f = q_params("hex2num", a[0])
            if d["DataMode"] not in ("fixed", "ufixed"):
                err("hex2num", "hex2num فقط quantizer ثابت "
                               "می‌گیرد")
            h = a[1]
            rows = [text("hex2num", c, "h")
                    for row in h.data for c in row] \
                if isinstance(h, CellArray) else \
                [text("hex2num", h, "h")]
            signed = 1 if d["DataMode"] == "fixed" else 0
            out = []
            for r in rows:
                try:
                    u = int(r, 16)
                except ValueError:
                    err("hex2num", f"رشتهٔ شانزده‌شانزدهی نیست: {r}")
                if u >= 2 ** w:
                    err("hex2num", "مقدار از پهنای quantizer "
                                   "بزرگ‌تر است")
                s = u - 2 ** w if signed and u >= 2 ** (w - 1) \
                    else u
                out.append(s * 2.0 ** (-f))
            return np.array(out, dtype=float).reshape(-1, 1)
        return ORIG["hex2num"](it, a)

    def cast_like(values, proto):
        if kind(proto) == "fi":
            d = ddict(proto)
            signed, w, scaling, f, slope, bias = nt_params(d)
            return make_fi_values(
                values, signed, w, scaling, f, slope, bias,
                ddict(d["fimath"]),
                bool(fscalar(d["HasLocalFimath"])))
        if kind(proto) == "numerictype":
            d = ddict(proto)
            if nt_is_float(d):
                return make_float_fi(values, d)
            signed, w, scaling, f, slope, bias = nt_params(d)
            if scaling == "Unspecified":
                err("cast", "numerictype با مقیاس نامشخص cast "
                            "نمی‌شود")
            return make_fi_values(values, signed, w, scaling, f,
                                  slope, bias, current_fm(),
                                  False)
        return None

    def b_cast(it, a):
        if len(a) == 3 and text_of(a[1]) == "like" and \
                kind(a[2]) in ("fi", "numerictype"):
            values = ddict(a[0])["Data"] if kind(a[0]) == "fi" \
                else mat("cast", a[0], "x")
            return cast_like(np.asarray(values), a[2])
        if a and kind(a[0]) == "fi" and len(a) == 2 and \
                text_of(a[1]) is not None:
            return ORIG["cast"](it, [ddict(a[0])["Data"], a[1]])
        if len(a) == 2 and kind(a[1]) in ("fi", "numerictype"):
            values = ddict(a[0])["Data"] if kind(a[0]) == "fi" \
                else mat("cast", a[0], "x")
            return cast_like(np.asarray(values), a[1])
        return ORIG["cast"](it, a)

    def b_rescale(it, a):
        if a and kind(a[0]) == "fi":
            d = ddict(a[0])
            signed, w, scaling, f, slope, bias = nt_params(d)
            fm = ddict(d["fimath"])
            local = bool(fscalar(d["HasLocalFimath"]))
            values = np.asarray(d["Data"])
            rest = a[1:]
            if len(rest) == 1 and text_of(rest[0]) is None:
                new_f = int(scalar("rescale", rest[0],
                                   "FractionLength"))
                return make_fi_values(values, signed, w,
                                      "BinaryPoint", new_f, None,
                                      0.0, fm, local)
            if len(rest) == 2 and all(
                    text_of(x) is None for x in rest):
                new_slope = scalar("rescale", rest[0], "slope")
                new_bias = scalar("rescale", rest[1], "bias")
                if new_slope <= 0:
                    err("rescale", "slope مثبت است")
                return make_fi_values(values, signed, w,
                                      "SlopeBias", None,
                                      new_slope, new_bias, fm,
                                      local)
            opts = {}
            i = 0
            while i + 1 < len(rest) and \
                    text_of(rest[i]) is not None:
                opts[text_of(rest[i])] = rest[i + 1]
                i += 2
            if "FractionLength" in opts:
                new_f = int(scalar(
                    "rescale", opts["FractionLength"],
                    "FractionLength"))
                return make_fi_values(values, signed, w,
                                      "BinaryPoint", new_f, None,
                                      0.0, fm, local)
            if "Slope" in opts or "Bias" in opts:
                new_slope = scalar("rescale", opts["Slope"],
                                   "Slope") if "Slope" in opts \
                    else slope
                new_bias = scalar("rescale", opts["Bias"],
                                  "Bias") if "Bias" in opts else bias
                return make_fi_values(values, signed, w,
                                      "SlopeBias", None,
                                      new_slope, new_bias, fm,
                                      local)
            err("rescale", "rescale(a,slope,bias) یا "
                           "rescale(a,fractionlength) است")
        return ORIG["rescale"](it, a)

    def b_abs(it, a):
        if a and kind(a[0]) == "fi":
            d = ddict(a[0])
            signed, w, scaling, f, slope, bias = nt_params(d)
            re, im = fi_exact_values(d)
            if im is not None:
                err("abs", "abs مختلط fi در این گام نیست")
            out = np.empty(re.shape, dtype=object)
            for idx in np.ndindex(re.shape):
                out[idx] = abs(re[idx])
            return quantize_values_to(out, None, signed, w,
                                      scaling, f, slope, bias,
                                      ddict(d["fimath"]),
                                      bool(fscalar(
                                          d["HasLocalFimath"])))
        return ORIG["abs"](it, a)

    def quantize_values_to(re, im, signed, w, scaling, f, slope,
                           bias, fm, local):
        slope_fr = Fraction(1, 2 ** f) if scaling == "BinaryPoint" \
            and f >= 0 else Fraction(2 ** (-f)) \
            if scaling == "BinaryPoint" else Fraction(slope)
        bias_fr = Fraction(bias)
        rounding, overflow = fm_rounding(fm), fm_overflow(fm)
        stored_re = np.empty(re.shape, dtype=object)
        stored_im = np.empty(re.shape, dtype=object) \
            if im is not None else None
        for idx in np.ndindex(re.shape):
            stored_re[idx] = quantize_exact(
                re[idx], signed, w, slope_fr, bias_fr, rounding,
                overflow)
            if stored_im is not None:
                stored_im[idx] = quantize_exact(
                    im[idx], signed, w, slope_fr, bias_fr,
                    rounding, overflow)
        return make_fi_stored(stored_re, stored_im, signed, w,
                              scaling, f, slope, bias, fm, local)

    # ---------- class identity and shape (D2) ----------
    CLASS_OF = {"fi": "fi", "fimath": "embedded.fimath",
                "numerictype": "embedded.numerictype",
                "quantizer": "embedded.quantizer",
                "fipref": "embedded.fipref"}

    def b_class(it, a):
        if a and kind(a[0]) in CLASS_OF:
            return CLASS_OF[kind(a[0])]
        return ORIG["class"](it, a)

    def b_isa(it, a):
        if a and kind(a[0]) in CLASS_OF and len(a) == 2:
            t = text_of(a[1])
            if t is not None:
                cls = CLASS_OF[kind(a[0])]
                hit = t == cls or \
                    (kind(a[0]) == "fi" and t == "numeric") or \
                    (cls.startswith("embedded.") and
                     t == cls.split(".", 1)[1])
                return logical_scalar(hit)
        return ORIG["isa"](it, a)

    def shape_fn(name):
        def body(it, a):
            if a and kind(a[0]) == "fi":
                data = np.asarray(ddict(a[0])["Data"])
                if name == "size":
                    if len(a) == 2:
                        dim = int(scalar(name, a[1], "dim"))
                        return num(data.shape[dim - 1]
                                   if 1 <= dim <= 2 else 1)
                    if nout(it) >= 2:
                        return multi_out(
                            it, [num(data.shape[0]),
                                 num(data.shape[1])])
                    return np.array([[float(data.shape[0]),
                                      float(data.shape[1])]])
                if name == "numel":
                    return num(data.size)
                if name == "length":
                    return num(max(data.shape) if data.size else 0)
                if name == "ndims":
                    return num(2)
                return logical_scalar(data.size == 0)
            return ORIG[name](it, a)
        return body

    def pred_fn(fn):
        def body(it, a):
            if len(a) != 1:
                err("is*", "یک ورودی می‌خواهد")
            return logical_scalar(fn(a[0]))
        return body

    def b_isfixed(it, a):
        if a and kind(a[0]) in ("fi", "numerictype"):
            return logical_scalar(
                ddict(a[0]).get("DataType") == "Fixed")
        return ORIG["isfixed"](it, a)

    def len_fn(name, key):
        def body(it, a):
            if a and kind(a[0]) in ("fi", "numerictype"):
                return num(fscalar(ddict(a[0])[key]))
            return ORIG[name](it, a)
        return body

    def repr_wrap(name):
        def body(it, a):
            if a and kind(a[0]) == "fi":
                d = ddict(a[0])
                data = np.asarray(d["Data"])
                if data.shape == (1, 1) and \
                        not np.iscomplexobj(data):
                    # exact representation fields (D8)
                    return d[name]
            return ORIG[name](it, a)
        return body

    # ---------- fi arithmetic (D3) ----------
    def operand(v, other_d, op):
        """(exact re, im, signed, w, f) for an fi or a double
        operand cast by the documented fi/double rules."""
        if kind(v) == "fi":
            d = ddict(v)
            signed, w, scaling, f, slope, bias = nt_params(d)
            if scaling != "BinaryPoint":
                err("fi", "حساب fi با مقیاس شیب و بایاس در این "
                          "گام نیست")
            re, im = fi_exact_values(d)
            return re, im, signed, w, f, d
        values = mat("fi", v, "عملوند")
        osigned, ow, _, of, _, _ = nt_params(other_d)
        if op in ("+", "-"):
            # double cast to the fi numerictype
            casted = make_fi_values(values, osigned, ow,
                                    "BinaryPoint", of, None, 0.0,
                                    ddict(other_d["fimath"]),
                                    False)
            re, im = fi_exact_values(ddict(casted))
            return re, im, osigned, ow, of, None
        # multiplication: same signedness/word length, best
        # precision fraction length
        casted = ORIG["fi"](None, [values, num(osigned),
                                   num(ow)])
        d = ddict(casted)
        re, im = fi_exact_values(d)
        return re, im, osigned, ow, int(fscalar(
            d["FractionLength"])), None

    def pick_fm(ld, rd):
        l_local = ld is not None and bool(
            fscalar(ld["HasLocalFimath"]))
        r_local = rd is not None and bool(
            fscalar(rd["HasLocalFimath"]))
        if l_local and r_local:
            lf, rf = ddict(ld["fimath"]), ddict(rd["fimath"])
            keys = ("RoundingMethod", "OverflowAction",
                    "ProductMode", "SumMode", "CastBeforeSum",
                    "ProductWordLength", "ProductFractionLength",
                    "SumWordLength", "SumFractionLength",
                    "MaxProductWordLength", "MaxSumWordLength")
            if any(str(lf[k]) != str(rf[k]) if isinstance(
                    lf[k], str) else fscalar(lf[k]) != fscalar(rf[k])
                    for k in keys):
                err("fi", "fimath محلی دو عملوند باید یکی باشد")
            return lf, True
        if l_local:
            return ddict(ld["fimath"]), True
        if r_local:
            return ddict(rd["fimath"]), True
        return current_fm(), False

    def sum_type(fm, s1, w1, f1, s2, w2, f2):
        s = s1 or s2
        f_full = max(f1, f2)
        w_full = s + (max(w1 - f1, w2 - f2) + 1 - s) + f_full
        mode = fm["SumMode"]
        if mode == "FullPrecision":
            w, f = w_full, f_full
            cap = int(fscalar(fm["MaxSumWordLength"]))
            if w > cap:
                f -= w - cap
                w = cap
            return s, w, "BinaryPoint", f, None, 0.0
        if mode == "KeepLSB":
            return s, int(fscalar(fm["SumWordLength"])), \
                "BinaryPoint", f_full, None, 0.0
        if mode == "KeepMSB":
            w = int(fscalar(fm["SumWordLength"]))
            return s, w, "BinaryPoint", f_full - (w_full - w), \
                None, 0.0
        # SpecifyPrecision
        w = int(fscalar(fm["SumWordLength"]))
        if fscalar(fm["SumSlopeAdjustmentFactor"]) != 1 or \
                fscalar(fm["SumBias"]) != 0:
            return s, w, "SlopeBias", None, \
                fscalar(fm["SumSlope"]), fscalar(fm["SumBias"])
        return s, w, "BinaryPoint", \
            int(fscalar(fm["SumFractionLength"])), None, 0.0

    def product_type(fm, s1, w1, f1, s2, w2, f2):
        s = s1 or s2
        w_full, f_full = w1 + w2, f1 + f2
        mode = fm["ProductMode"]
        if mode == "FullPrecision":
            w, f = w_full, f_full
            cap = int(fscalar(fm["MaxProductWordLength"]))
            if w > cap:
                f -= w - cap
                w = cap
            return s, w, "BinaryPoint", f, None, 0.0
        if mode == "KeepLSB":
            return s, int(fscalar(fm["ProductWordLength"])), \
                "BinaryPoint", f_full, None, 0.0
        if mode == "KeepMSB":
            w = int(fscalar(fm["ProductWordLength"]))
            return s, w, "BinaryPoint", f_full - (w_full - w), \
                None, 0.0
        w = int(fscalar(fm["ProductWordLength"]))
        if fscalar(fm["ProductSlopeAdjustmentFactor"]) != 1 or \
                fscalar(fm["ProductBias"]) != 0:
            return s, w, "SlopeBias", None, \
                fscalar(fm["ProductSlope"]), \
                fscalar(fm["ProductBias"])
        return s, w, "BinaryPoint", \
            int(fscalar(fm["ProductFractionLength"])), None, 0.0

    def fi_binop(op, lv, rv):
        if kind(lv) != "fi" and kind(rv) != "fi":
            return None
        if op in ("/", "./", "\\", ".\\", "^", ".^"):
            err("fi", f"عملگر {op} روی fi در این گام نیست")
        ld = ddict(lv) if kind(lv) == "fi" else None
        rd = ddict(rv) if kind(rv) == "fi" else None
        base_d = ld if ld is not None else rd
        if op in ("==", "~=", "<", ">", "<=", ">=", "&", "|"):
            lre, lim, _, _, _, _ = operand(lv, base_d, "+")
            rre, rim, _, _, _, _ = operand(rv, base_d, "+")
            lre, lim, rre, rim = broadcast_pair(
                "fi", lre, lim, rre, rim)
            out = np.empty(lre.shape, dtype=bool)
            for idx in np.ndindex(lre.shape):
                if lim is not None and op not in ("==", "~=",
                                                  "&", "|"):
                    err("fi", "مقایسهٔ ترتیبی مختلط fi نیست")
                l, r = lre[idx], rre[idx]
                if lim is not None:
                    l = complex(float(l), float(lim[idx]))
                    r = complex(float(r), float(rim[idx]))
                out[idx] = {
                    "==": l == r, "~=": l != r, "<": l < r,
                    ">": l > r, "<=": l <= r, ">=": l >= r,
                    "&": bool(l) and bool(r),
                    "|": bool(l) or bool(r)}[op]
            return out
        if op not in ("+", "-", "*", ".*"):
            err("fi", f"عملگر {op} روی fi در این گام نیست")
        lre, lim, s1, w1, f1, _ = operand(lv, base_d, op)
        rre, rim, s2, w2, f2, _ = operand(rv, base_d, op)
        fm, local = pick_fm(ld, rd)
        if op == "*" and lre.size > 1 and rre.size > 1:
            # matrix product: exact inner products, product type
            if lre.shape[1] != rre.shape[0]:
                err("fi", "ابعاد ضرب ماتریسی fi نمی‌خواند")
            if lim is not None or rim is not None:
                err("fi", "ضرب ماتریسی مختلط fi در این گام نیست")
            shape = (lre.shape[0], rre.shape[1])
            out = np.empty(shape, dtype=object)
            for i in range(shape[0]):
                for j in range(shape[1]):
                    out[i, j] = sum(
                        (lre[i, k] * rre[k, j]
                         for k in range(lre.shape[1])),
                        Fraction(0))
            s, w, scaling, f, slope, bias = product_type(
                fm, s1, w1, f1, s2, w2, f2)
            return quantize_values_to(out, None, s, w, scaling,
                                      f, slope, bias, fm, local)
        lre, lim, rre, rim = broadcast_pair("fi", lre, lim,
                                            rre, rim)
        if op in ("+", "-"):
            s, w, scaling, f, slope, bias = sum_type(
                fm, s1, w1, f1, s2, w2, f2)
            if fm["SumMode"] != "FullPrecision" and \
                    fscalar(fm["CastBeforeSum"]):
                # cast both operands to the sum type first
                def cast_vals(re, im):
                    casted = quantize_values_to(
                        re, im, s, w, scaling, f, slope, bias,
                        fm, local)
                    return fi_exact_values(ddict(casted))
                lre, lim = cast_vals(lre, lim)
                rre, rim = cast_vals(rre, rim)
                lre, lim, rre, rim = broadcast_pair(
                    "fi", lre, lim, rre, rim)
            sign = 1 if op == "+" else -1
            out_re = np.empty(lre.shape, dtype=object)
            out_im = np.empty(lre.shape, dtype=object) \
                if lim is not None else None
            for idx in np.ndindex(lre.shape):
                out_re[idx] = lre[idx] + sign * rre[idx]
                if out_im is not None:
                    out_im[idx] = lim[idx] + sign * rim[idx]
            return quantize_values_to(out_re, out_im, s, w,
                                      scaling, f, slope, bias,
                                      fm, local)
        # multiplication (elementwise or scalar)
        s, w, scaling, f, slope, bias = product_type(
            fm, s1, w1, f1, s2, w2, f2)
        out_re = np.empty(lre.shape, dtype=object)
        out_im = np.empty(lre.shape, dtype=object) \
            if lim is not None else None
        for idx in np.ndindex(lre.shape):
            if out_im is None:
                out_re[idx] = lre[idx] * rre[idx]
            else:
                out_re[idx] = lre[idx] * rre[idx] - \
                    lim[idx] * rim[idx]
                out_im[idx] = lre[idx] * rim[idx] + \
                    lim[idx] * rre[idx]
        return quantize_values_to(out_re, out_im, s, w, scaling,
                                  f, slope, bias, fm, local)

    def fi_unop(op, v):
        if kind(v) != "fi":
            return None
        d = ddict(v)
        if op == "~":
            return np.asarray(d["Data"]) == 0
        if op == "+":
            return clone_struct(v)
        if op == "-":
            signed, w, scaling, f, slope, bias = nt_params(d)
            re, im = fi_exact_values(d)
            out_re = np.empty(re.shape, dtype=object)
            out_im = np.empty(re.shape, dtype=object) \
                if im is not None else None
            for idx in np.ndindex(re.shape):
                out_re[idx] = -re[idx]
                if out_im is not None:
                    out_im[idx] = -im[idx]
            return quantize_values_to(
                out_re, out_im, signed, w, scaling, f, slope,
                bias, ddict(d["fimath"]),
                bool(fscalar(d["HasLocalFimath"])))
        return None

    def binop_hook(op, lv, rv):
        out = fi_binop(op, lv, rv)
        if out is not None:
            return out
        if PREV_BINOP is not None:
            return PREV_BINOP(op, lv, rv)
        return None

    def unop_hook(op, v):
        out = fi_unop(op, v)
        if out is not None:
            return out
        if PREV_UNOP is not None:
            return PREV_UNOP(op, v)
        return None

    # delegate misses to the predecessor hook (lazy load order
    # can place this hook above side-preloaded setters; see
    # the same fix in ext_compat449)
    PREV_TRANSPOSE = getattr(_mr, "_FIXED_TRANSPOSE_HOOK", None)

    def transpose_hook(v, conjugate):
        if kind(v) != "fi":
            if PREV_TRANSPOSE is not None:
                return PREV_TRANSPOSE(v, conjugate)
            return None
        d = copy.deepcopy(ddict(v))
        for key in ("Data", "data", "StoredInteger", "int"):
            arr = np.asarray(d[key])
            t = arr.T
            if conjugate and np.iscomplexobj(t):
                t = np.conj(t)
            d[key] = np.array(t)
        if np.asarray(d["Data"]).shape == (1, 1):
            pass
        else:
            d["Value"] = ""
        return struct(d)

    _mr._SYS_BINOP_HOOK = binop_hook
    _mr._SYS_UNOP_HOOK = unop_hook
    _mr._FIXED_TRANSPOSE_HOOK = transpose_hook

    # ---------- property assignment (D2/D4/D7) ----------
    NT_ASSIGN = ("WordLength", "FractionLength", "Signed",
                 "Signedness", "Slope", "Bias",
                 "SlopeAdjustmentFactor", "FixedExponent",
                 "Scaling", "DataTypeMode", "DataType")
    FM_ASSIGN = ("RoundingMethod", "OverflowAction",
                 "ProductMode", "SumMode", "CastBeforeSum",
                 "ProductWordLength", "ProductFractionLength",
                 "ProductFixedExponent", "ProductSlope",
                 "ProductSlopeAdjustmentFactor", "ProductBias",
                 "SumWordLength", "SumFractionLength",
                 "SumFixedExponent", "SumSlope",
                 "SumSlopeAdjustmentFactor", "SumBias",
                 "MaxProductWordLength", "MaxSumWordLength")

    def assign_hook(value, field, val):
        k = kind(value)
        if k is None:
            if PREV_ASSIGN is not None:
                return PREV_ASSIGN(value, field, val)
            return None
        d = ddict(value)
        if k == "fi":
            if field in ("Data", "data"):
                signed, w, scaling, f, slope, bias = \
                    nt_params(d)
                return make_fi_values(
                    mat("fi", val, "Data"), signed, w, scaling,
                    f, slope, bias, ddict(d["fimath"]),
                    bool(fscalar(d["HasLocalFimath"])))
            if field == "numerictype":
                if kind(val) != "numerictype":
                    err("fi", "numerictype لازم است")
                nt = ddict(val)
                if nt_is_float(nt):
                    return make_float_fi(
                        np.asarray(d["Data"]), nt)
                signed, w, scaling, f, slope, bias = \
                    nt_params(nt)
                return make_fi_values(
                    np.asarray(d["Data"]), signed, w, scaling,
                    f, slope, bias, ddict(d["fimath"]),
                    bool(fscalar(d["HasLocalFimath"])))
            if field == "fimath":
                if kind(val) != "fimath":
                    err("fi", "fimath لازم است")
                return b_setfimath(None, [value, val])
            if field in NT_ASSIGN:
                if field in ("DataTypeMode", "DataType"):
                    t = text("fi", val, field)
                    key = t if t in FLOAT_NT else \
                        "scaled" if "Scaled" in t else None
                    if key is None:
                        err("fi", f"{field} معتبر نیست")
                    signed, w, scaling, f, slope, bias = \
                        nt_params(d)
                    nt = make_float_nt(key, signed, w, f,
                                       scaling, slope, bias)
                    return make_float_fi(np.asarray(d["Data"]),
                                         ddict(nt))
                nt = ORIG["numerictype"](
                    None, [d["numerictype"], field, val])
                signed, w, scaling, f, slope, bias = \
                    nt_params(ddict(nt))
                if scaling == "Unspecified":
                    err("fi", "مقیاس نامشخص به fi نمی‌نشیند")
                return make_fi_values(
                    np.asarray(d["Data"]), signed, w, scaling,
                    f, slope, bias, ddict(d["fimath"]),
                    bool(fscalar(d["HasLocalFimath"])))
            if field in FM_ASSIGN:
                fm = ORIG["fimath"](
                    None, [d["fimath"], field, val])
                return b_setfimath(None, [value, fm])
            err("fi", f"ویژگی {field} در fi نوشتنی نیست")
        if k == "numerictype":
            if field in NT_ASSIGN:
                if field in ("DataTypeMode", "DataType"):
                    t = text("numerictype", val, field)
                    key = t if t in FLOAT_NT else \
                        "scaled" if "Scaled" in t else None
                    if key is None:
                        err("numerictype", f"{field} معتبر نیست")
                    signed, w, scaling, f, slope, bias = \
                        nt_params(d)
                    return make_float_nt(key, signed, w, f,
                                         scaling, slope, bias)
                return ORIG["numerictype"](
                    None, [value, field, val])
            err("numerictype",
                f"ویژگی {field} در numerictype نوشتنی نیست")
        if k == "fimath":
            if field in FM_ASSIGN:
                new = ddict(fimath_apply(
                    None, [value, field, val]))
                d.clear()
                d.update(new)
                value.fields = list(d.keys())
                return value
            err("fimath", f"ویژگی {field} در fimath نوشتنی نیست")
        if k == "quantizer":
            if field in ("DataMode", "Mode", "RoundMode",
                         "OverflowMode", "Format"):
                fresh = ddict(ORIG["quantizer"](
                    None, [field, val]))
                for key in ("DataMode", "Mode", "RoundMode",
                            "OverflowMode", "Format"):
                    d[key] = fresh[key]
                value.fields = list(d.keys())
                return value
            err("quantizer",
                f"ویژگی {field} در quantizer نوشتنی نیست")
        if k == "fipref":
            if field in PREF_KEYS:
                parsed = ddict(ORIG["fipref"](None, [field, val]))
                d[field] = parsed[field]
                current_pref()[field] = parsed[field]
                value.fields = list(d.keys())
                return value
            err("fipref", f"ویژگی {field} در fipref نوشتنی نیست")
        return None

    _mr._HANDLE_STRUCT_ASSIGN_HOOK = assign_hook

    # ---------- registration ----------
    S = {}

    def add(name, fn, help_text, arity=(-1, 1)):
        S[name] = (fn, help_text, arity, cat)

    def override(name, fn, note, arity=None):
        help_text = ORIG_HELP.get(name, name)
        if note:
            help_text = help_text + "\n" + note
        S[name] = (fn, help_text,
                   arity or ORIG_ARITY.get(name, (-1, 1)), cat)

    override("fi", fi_ctor("fi", None),
             "globalfimath و DataTypeOverride ‏fipref بر ساخت "
             "اثر دارد؛ numerictype شناور و scaled-double نیز "
             "پذیرفته می‌شود.")
    override("sfi", fi_ctor("sfi", 1), "")
    override("ufi", fi_ctor("ufi", 0), "")
    override("fimath", b_fimath,
             "fimath() ‏globalfimath جاری را می‌دهد.")
    override("numerictype", b_numerictype,
             "numerictype('double') و 'single' و 'boolean' و "
             "scaled-double نیز هست.")
    override("quantizer", b_quantizer,
             "حالت Max و Min و شمارنده‌ها با quantize "
             "به‌روز می‌شود.")
    override("fipref", b_fipref,
             "تنظیم در نشست می‌ماند و DataTypeOverride بر "
             "ساخت fi اثر دارد.")
    override("quantize", b_quantize,
             "حالت quantizer درجا به‌روز می‌شود.")
    override("setfimath", b_setfimath, "")
    override("removefimath", b_removefimath, "")
    override("lowerbound", bound_wrap("lowerbound"), "")
    override("upperbound", bound_wrap("upperbound"), "")
    for nm in ("bin", "hex", "oct", "dec", "sdec"):
        override(nm, repr_wrap(nm),
                 "برای WordLength بیش از ۵۳ بیت نمایش دقیق است.")
    override("isfixed", b_isfixed, "")
    override("wordlength", len_fn("wordlength", "WordLength"),
             "برای fi و numerictype نیز هست.")
    override("fractionlength",
             len_fn("fractionlength", "FractionLength"),
             "برای fi و numerictype نیز هست.")
    override("double", b_double,
             "double(a) مقدار واقعی fi است.")
    override("single", b_single, "single(a) مقدار واقعی fi است.")
    override("logical", b_logical,
             "logical(a) ناصفر بودن fi است.")
    override("eps", b_eps,
             "eps(a) شیب fi و eps(q) گام quantizer است.")
    override("range", b_range,
             "range(a) بازهٔ fi و range(q) بازهٔ quantizer است.",
             arity=(-1, 2))
    override("num2hex", b_num2hex,
             "num2hex(q,x) نمایش شانزده‌شانزدهی با quantizer "
             "است.")
    override("hex2num", b_hex2num,
             "hex2num(q,h) وارون num2hex با quantizer است.")
    override("realmax", b_realmax,
             "realmax(a) و realmax(q) بزرگ‌ترین مقدار نمایان‌پذیر "
             "است.")
    override("realmin", b_realmin,
             "realmin(a) و realmin(q) کوچک‌ترین مقدار مثبت "
             "نرمال است.")
    override("cast", b_cast,
             "cast(x,'like',a) و cast(a,'double') برای fi هست.")
    override("rescale", b_rescale,
             "rescale(a,slope,bias) مقیاس fi را عوض می‌کند.")
    override("abs", b_abs, "abs(a) قدر مطلق fi است.")
    override("class", b_class,
             "class(fi) برابر 'fi' و مانند آن است.")
    override("isa", b_isa, "isa(a,'fi') درست است.")
    for nm in ("size", "numel", "length", "ndims", "isempty"):
        override(nm, shape_fn(nm),
                 "برای fi اندازهٔ دادهٔ آن است.")
    override("reset", b_reset,
             "reset(q) حالت quantizer و reset(fipref) ترجیح‌ها "
             "را بازنشانی می‌کند.")

    add("globalfimath", b_globalfimath,
        "F = globalfimath()\nfimath سراسری را می‌خواند یا با "
        "globalfimath(F) می‌نشاند.\n"
        "مثال: F = globalfimath()", (-1, 1))
    add("resetglobalfimath", b_resetglobalfimath,
        "F = resetglobalfimath()\nfimath سراسری را به پیش‌فرض "
        "کارخانه برمی‌گرداند.\n"
        "مثال: F = resetglobalfimath()", (0, 1))
    add("removeglobalfimathpref", b_removeglobalfimathpref,
        "removeglobalfimathpref()\nfimath سراسری ذخیره‌شده را "
        "از ترجیح‌ها برمی‌دارد؛ نشست جاری دست نمی‌خورد.\n"
        "مثال: x = removeglobalfimathpref()", (0, 1))
    add("savefipref", b_savefipref,
        "P = savefipref()\nترجیح‌های fi جاری را برای نشست بعد "
        "ذخیره می‌کند.\nمثال: P = savefipref()", (0, 1))
    add("unitquantize", b_unitquantize,
        "y = unitquantize(q,x)\nمانند quantize است جز عددهای "
        "در فاصلهٔ eps از ‎+1.\n"
        "مثال: y = unitquantize(quantizer([4 3]),0.5)", (2, 1))
    add("assignmentquantizer", b_assignmentquantizer,
        "q = assignmentquantizer(a)\nquantizer با ویژگی‌های fi "
        "می‌سازد.\n"
        "مثال: q = assignmentquantizer(fi(pi,1,8,3))", (1, 1))
    add("exponentlength", b_exponentlength,
        "e = exponentlength(q)\nطول نمای quantizer شناور است.\n"
        "مثال: e = exponentlength(quantizer('float',[6 3]))",
        (1, 1))
    add("exponentbias", b_exponentbias,
        "b = exponentbias(q)\nبایاس نمای quantizer شناور است.\n"
        "مثال: b = exponentbias(quantizer('float',[6 3]))",
        (1, 1))
    add("tostring", b_tostring,
        "s = tostring(q)\nشیء نقطهٔ ثابت را به رشته بدل "
        "می‌کند.\nمثال: s = tostring(quantizer([6 2]))", (1, 1))
    add("noverflows", q_state_fn("noverflows", "NOverflows"),
        "n = noverflows(q)\nشمار سرریزهای quantizer است.\n"
        "مثال: n = noverflows(quantizer())", (1, 1))
    add("nunderflows", q_state_fn("nunderflows", "NUnderflows"),
        "n = nunderflows(q)\nشمار زیرریزهای quantizer است.\n"
        "مثال: n = nunderflows(quantizer())", (1, 1))
    add("noperations", q_state_fn("noperations", "NOperations"),
        "n = noperations(q)\nشمار عملیات کوانتیزهٔ quantizer "
        "است.\nمثال: n = noperations(quantizer())", (1, 1))
    add("maxlog", q_state_fn("maxlog", "Max"),
        "y = maxlog(q)\nبیشینهٔ ثبت‌شدهٔ quantizer است.\n"
        "مثال: y = maxlog(quantizer())", (1, 1))
    add("minlog", q_state_fn("minlog", "Min"),
        "y = minlog(q)\nکمینهٔ ثبت‌شدهٔ quantizer است.\n"
        "مثال: y = minlog(quantizer())", (1, 1))
    add("resetlog", b_resetlog,
        "q = resetlog(q)\nثبت حالت quantizer را پاک می‌کند.\n"
        "مثال: q = resetlog(quantizer())", (1, 1))
    add("isnumerictype",
        pred_fn(lambda v: kind(v) == "numerictype"),
        "tf = isnumerictype(T)\nآیا ورودی numerictype است؟\n"
        "مثال: tf = isnumerictype(numerictype())", (1, 1))
    add("isscaleddouble",
        pred_fn(lambda v: kind(v) in ("fi", "numerictype") and
                ddict(v).get("DataType") == "ScaledDouble"),
        "tf = isscaleddouble(a)\nآیا نوع scaled-double است؟\n"
        "مثال: tf = isscaleddouble(fi(pi))", (1, 1))
    add("isboolean",
        pred_fn(lambda v: kind(v) in ("fi", "numerictype") and
                ddict(v).get("DataType") == "boolean"),
        "tf = isboolean(a)\nآیا نوع boolean است؟\n"
        "مثال: tf = isboolean(numerictype('boolean'))", (1, 1))
    return S
