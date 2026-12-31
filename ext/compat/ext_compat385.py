"""Plan-2 step 385 (Lane 1): bitwise/base-conversion defects
D1-D5 of fuzz382-fa.md (544/12156 elements mismatched before).

Each defect checked against the documented MathWorks contract:

- D1 typed class/width loss: bitand/bitor/bitxor return the same
  data type as A and B (a scalar double combined with an integer
  type gives the integer type; two different integer types, or an
  integer type with a nonscalar double, are errors); bitshift,
  bitcmp, bitget and bitset return the same data type as A.  An
  assumedtype must name that same integer type when the input is
  already typed.  Width and sign therefore come from the class:
  bitshift(uint8(1),8) is uint8 0, bitcmp(uint8(5)) is uint8 250,
  bitand(int8(-1),int8(15)) is int8 15.  64-bit typed values are
  read as exact Python ints, never through double.  Closing D1
  also needed the int64/uint64 conversion itself exact: the
  ext_fuzz222 round-half-away computed floor(abs(v)+0.5) in
  double, so uint64(9007199254740991) gave 9007199254740992
  (27 typed fuzz elements); int64/uint64/cast to a 64-bit class
  now round through math.modf, whose parts are exact.
- D2 logical class loss: bitand/bitor/bitxor of two logicals (or
  a logical and a scalar double 0/1) return logical.  Logical A
  is not a documented input of bitshift/bitcmp/bitget/bitset
  (their A data types are double and the integer classes), so it
  is an error there instead of a silent double.
- D3 bare bitmax: closed in mr.py (the bare-name zero-input list
  gains "bitmax", beside eps/intmin/intmax); x=bitmax; works.
- D4 silent 2^64 wrap: the fuzz reference expected
  dec2bin(2^64) = '1' followed by 64 zeros, bitand(2^64,1) = 0
  and bitcmp(2^64) = 2^64.  That sub-claim is REJECTED: the
  dec2bin/dec2hex pages state a double/single input must be
  >= intmin('int64') and < 2^64, and the bitwise pages treat a
  double as uint64 with every element inside the assumedtype
  range, which 2^64 is not.  All three are errors now (the
  catalogue allowed "or an error"); the 72 precision elements
  of fuzz382 stay mismatched as a reference error, as the six
  fopen 'rb' elements did at step 377.  The root cause was the
  range check comparing a double against 2^64-1, which rounds
  to 2^64; the bound is now the exact power of two.
- D5 invalid arguments accepted: bitcmp's legacy n form (kept:
  test_mr and fuzz222 pin bitcmp(5,4)=10, although the current
  MathWorks page documents only bitcmp(A) and
  bitcmp(A,assumedtype)) now requires an integer scalar n with
  1<=n<=width, n before assumedtype, and a text assumedtype;
  dec2bin/dec2hex minDigits and dec2base/base2dec base must be
  integer scalars (base within 2..36).  All six catalogue cases
  raise EvalError.

Closed later (issues #31-#34, fuzz1026 D1-D4): several dec2*
values give a char matrix (one zero-padded row per element),
dec2bin/dec2hex convert negatives in two's complement (typed
integers fill their class width; doubles take the smallest
signed width holding the value), truncate fractions, and
accept minDigits 0; bitset treats any nonzero value as set;
and single input is an error in all seven bit* functions, as
the documented types exclude it.  No new builtin names.
"""
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]

    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title

    TYPES = {"uint8": (8, False), "uint16": (16, False),
             "uint32": (32, False), "uint64": (64, False),
             "int8": (8, True), "int16": (16, True),
             "int32": (32, True), "int64": (64, True)}

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def unwrap(v):
        if isinstance(v, _mr.SparseArray):
            return v.full()
        if isinstance(v, _mr.GpuArray):
            return v.data
        return v

    def class_of(v):
        """'logical', an integer class name, 'double', or None
        for non-numeric values."""
        v = unwrap(v)
        if type(v) is np.ndarray:
            if v.dtype == bool:
                return "logical"
            if v.dtype.kind in "iu" and str(v.dtype) in TYPES:
                return str(v.dtype)
            if v.dtype.kind in "fc":
                return "double"
        return None

    def is_scalar(v):
        v = unwrap(v)
        return type(v) is np.ndarray and v.size == 1

    def parse_assumed(name, arg):
        """Assumedtype name or None; arg None means absent."""
        if arg is None:
            return None
        text = text_of(arg)
        if text is None or text.strip().lower() not in TYPES:
            err(name, "نوع فرضی یکی از uint8..uint64 و "
                      "int8..int64 است")
        return text.strip().lower()

    def values(name, value, width, signed):
        """Integer array as unsigned bit patterns (Python ints
        in an object array).  Typed values stay exact; double
        values must be finite integers inside the range, whose
        upper bound is tested against the exact power of two
        (2^64 itself is outside uint64, never wrapped to 0)."""
        cls = class_of(value)
        if cls is None:
            err(name, "ورودی عددی صحیح می‌خواهد")
        arr = unwrap(value)
        lo = -(1 << (width - 1)) if signed else 0
        hi = (1 << (width - 1)) - 1 if signed else (1 << width) - 1
        mask = (1 << width) - 1
        out = np.empty(arr.shape, dtype=object)
        if cls != "double":
            for idx in np.ndindex(arr.shape) if arr.size else []:
                v = int(arr[idx])
                if not lo <= v <= hi:
                    err(name, f"مقدار بیرون از بازهٔ نوع فرضی "
                              f"[{lo}, {hi}] است")
                out[idx] = v & mask
            return out
        if np.iscomplexobj(arr) and np.any(arr.imag != 0):
            err(name, "ورودی مختلط نیست")
        arr = np.asarray(arr.real if np.iscomplexobj(arr) else arr,
                         dtype=float)
        if arr.size and (not np.all(np.isfinite(arr))
                         or np.any(arr != np.round(arr))):
            err(name, "ورودی باید عدد صحیح متناهی باشد")
        bound = float(1 << (width - 1 if signed else width))
        if arr.size and (arr.min() < lo or arr.max() >= bound):
            err(name, f"مقدار بیرون از بازهٔ نوع فرضی "
                      f"[{lo}, {hi}] است")
        for idx in np.ndindex(arr.shape) if arr.size else []:
            out[idx] = int(arr[idx]) & mask
        return out

    def result(bits, width, signed, out_class):
        """Bit patterns back to the output class: the typed
        class, logical, or double (signed types reinterpret the
        top bit, two's complement)."""
        vals = []
        for idx in np.ndindex(bits.shape) if bits.size else []:
            v = int(bits[idx]) & ((1 << width) - 1)
            if signed and v >= (1 << (width - 1)):
                v -= 1 << width
            vals.append(v)
        if out_class == "logical":
            return np.array([bool(v) for v in vals],
                            dtype=bool).reshape(bits.shape)
        if out_class in TYPES:
            return np.array(vals, dtype=object) \
                .astype(np.dtype(out_class)).reshape(bits.shape)
        return np.array([float(v) for v in vals],
                        dtype=float).reshape(bits.shape)

    def reject_single(name, *args):
        # Issue #34: documented bit* input types exclude single.
        for v in args:
            if _mr._is_single(unwrap(v)):
                err(name, "ورودی single پذیرفته نیست؛ double یا "
                          "کلاس صحیح لازم است")

    def broadcast(name, arrays):
        try:
            return np.broadcast_arrays(*arrays)
        except ValueError:
            err(name, "ابعاد ورودی‌ها با پخش ضمنی نمی‌خواند")

    def int_scalar(name, arg, what):
        """An integer scalar argument (n, base, minDigits):
        non-scalar, non-integer, NaN/Inf and text are errors,
        never truncated."""
        cls = class_of(arg)
        if cls is None or not is_scalar(arg):
            err(name, f"{what} اسکالر عدد صحیح است")
        arr = unwrap(arg)
        if cls == "double":
            v = arr.ravel()[0]
            if np.iscomplexobj(arr) or not math.isfinite(float(v)) \
                    or float(v) != round(float(v)):
                err(name, f"{what} اسکالر عدد صحیح است")
            return int(v)
        return int(arr.ravel()[0])

    def typed_width(name, cls, assumed):
        """(width, signed, out_class) for a single-A function."""
        if cls == "logical":
            err(name, "ورودی A عددی است: double یا کلاس صحیح؛ "
                      "logical نیست")
        if cls in TYPES:
            if assumed is not None and assumed != cls:
                err(name, f"نوع فرضی باید همان کلاس ورودی "
                          f"({cls}) باشد")
            width, signed = TYPES[cls]
            return width, signed, cls
        width, signed = TYPES[assumed] if assumed else (64, False)
        return width, signed, "double"

    # ------------------------------------------------ pair ops
    def make_pair(name):
        ops = {"bitand": lambda x, y: x & y,
               "bitor": lambda x, y: x | y,
               "bitxor": lambda x, y: x ^ y}

        def run(it, a):
            if len(a) not in (2, 3):
                err(name, f"{name}(A, B) یا "
                          f"{name}(A, B, 'uint8')")
            reject_single(name, a[0], a[1])
            assumed = parse_assumed(
                name, a[2] if len(a) == 3 else None)
            ca, cb = class_of(a[0]), class_of(a[1])
            if ca is None or cb is None:
                err(name, "ورودی عددی صحیح می‌خواهد")
            typed = [c for c in (ca, cb) if c in TYPES]
            if "logical" in (ca, cb):
                other = cb if ca == "logical" else ca
                other_arg = a[1] if ca == "logical" else a[0]
                if assumed is not None or typed or \
                        other not in ("logical", "double") or \
                        (other == "double"
                         and not is_scalar(other_arg)):
                    err(name, "A و B هر دو logical باشند، یا "
                              "یکی logical و دیگری اسکالر "
                              "double صفر یا یک")
                width, signed, out_class = 1, False, "logical"
            elif typed:
                if len(set(typed)) > 1:
                    err(name, "A و B باید یک کلاس صحیح داشته "
                              "باشند؛ کلاس‌های متفاوت خطاست")
                cls = typed[0]
                for c, arg in ((ca, a[0]), (cb, a[1])):
                    if c == "double" and not is_scalar(arg):
                        err(name, "کلاس صحیح فقط با همان کلاس "
                                  "یا اسکالر double می‌آید")
                if assumed is not None and assumed != cls:
                    err(name, f"نوع فرضی باید همان کلاس ورودی "
                              f"({cls}) باشد")
                width, signed = TYPES[cls]
                out_class = cls
            else:
                width, signed = TYPES[assumed] if assumed \
                    else (64, False)
                out_class = "double"
            x, y = broadcast(name, [
                values(name, a[0], width, signed),
                values(name, a[1], width, signed)])
            out = np.empty(x.shape, dtype=object)
            for idx in np.ndindex(x.shape) if x.size else []:
                out[idx] = ops[name](int(x[idx]), int(y[idx]))
            return result(out, width, signed, out_class)
        return run

    # ------------------------------------------------ bitshift
    def bitshift(it, a):
        if len(a) not in (2, 3):
            err("bitshift", "bitshift(A, k) یا "
                            "bitshift(A, k, 'int16')")
        reject_single("bitshift", a[0], a[1])
        assumed = parse_assumed(
            "bitshift", a[2] if len(a) == 3 else None)
        width, signed, out_class = typed_width(
            "bitshift", class_of(a[0]), assumed)
        bits = values("bitshift", a[0], width, signed)
        shifts = values("bitshift", a[1], 64, True)
        shifts = np.array(
            [v - (1 << 64) if v >= (1 << 63) else v
             for v in shifts.ravel()], dtype=object) \
            .reshape(shifts.shape)
        bits, shifts = broadcast("bitshift", [bits, shifts])
        mask = (1 << width) - 1
        out = np.empty(bits.shape, dtype=object)
        for idx in np.ndindex(bits.shape) if bits.size else []:
            v, k = int(bits[idx]), int(shifts[idx])
            if k >= 0:
                v = (v << k) & mask if k < width else 0
            elif signed:
                sv = v - (1 << width) \
                    if v >= (1 << (width - 1)) else v
                v = (sv >> -k) & mask
            else:
                v = v >> -k if -k < width else 0
            out[idx] = v
        return result(out, width, signed, out_class)

    # ------------------------------------------------ bitcmp
    def bitcmp(it, a):
        if len(a) not in (1, 2, 3):
            err("bitcmp", "bitcmp(A) یا bitcmp(A, n) یا "
                          "bitcmp(A, 'uint8') یا "
                          "bitcmp(A, n, 'uint8')")
        n, assumed = None, None
        if len(a) == 2:
            if text_of(a[1]) is not None:
                assumed = parse_assumed("bitcmp", a[1])
            else:
                n = int_scalar("bitcmp", a[1], "شمار بیت n")
        elif len(a) == 3:
            if text_of(a[1]) is not None \
                    or text_of(a[2]) is None:
                err("bitcmp", "ترتیب bitcmp(A, n, 'uint8') "
                              "است؛ n پیش از نوع فرضی می‌آید")
            n = int_scalar("bitcmp", a[1], "شمار بیت n")
            assumed = parse_assumed("bitcmp", a[2])
        reject_single("bitcmp", a[0])
        width, signed, out_class = typed_width(
            "bitcmp", class_of(a[0]), assumed)
        if n is None:
            n = width
        if not 1 <= n <= width:
            err("bitcmp", f"شمار بیت n میان 1 و {width} است")
        bits = values("bitcmp", a[0], width, signed)
        mask = (1 << n) - 1
        out = np.empty(bits.shape, dtype=object)
        for idx in np.ndindex(bits.shape) if bits.size else []:
            out[idx] = (~int(bits[idx])) & mask
        return result(out, width, signed, out_class)

    # ------------------------------------------------ bitget/set
    def positions(name, arg, width):
        pos = values(name, arg, 64, True)
        pos = np.array(
            [v - (1 << 64) if v >= (1 << 63) else v
             for v in pos.ravel()], dtype=object).reshape(pos.shape)
        for idx in np.ndindex(pos.shape) if pos.size else []:
            if not 1 <= int(pos[idx]) <= width:
                err(name, f"شمارهٔ بیت میان 1 و {width} است")
        return pos

    def bitget(it, a):
        if len(a) not in (2, 3):
            err("bitget", "bitget(A, bit) یا "
                          "bitget(A, bit, 'uint8')")
        reject_single("bitget", a[0], a[1])
        assumed = parse_assumed(
            "bitget", a[2] if len(a) == 3 else None)
        width, signed, out_class = typed_width(
            "bitget", class_of(a[0]), assumed)
        bits = values("bitget", a[0], width, signed)
        pos = positions("bitget", a[1], width)
        bits, pos = broadcast("bitget", [bits, pos])
        out = np.empty(bits.shape, dtype=object)
        for idx in np.ndindex(bits.shape) if bits.size else []:
            out[idx] = (int(bits[idx]) >> (int(pos[idx]) - 1)) & 1
        return result(out, width, signed, out_class)

    def bitset(it, a):
        if len(a) not in (2, 3, 4):
            err("bitset", "bitset(A, bit) یا "
                          "bitset(A, bit, value) یا "
                          "bitset(A, bit, value, 'uint8')")
        rest = list(a[2:])
        assumed = None
        if rest and text_of(rest[-1]) is not None:
            assumed = parse_assumed("bitset", rest.pop())
        if len(rest) > 1:
            err("bitset", "bitset(A, bit, value, 'uint8')")
        reject_single("bitset", a[0], a[1],
                      *([rest[0]] if rest else []))
        width, signed, out_class = typed_width(
            "bitset", class_of(a[0]), assumed)
        bits = values("bitset", a[0], width, signed)
        pos = positions("bitset", a[1], width)
        vals = values("bitset", rest[0], 64, True) if rest \
            else np.array([[1]], dtype=object)
        vals = np.array(
            [v - (1 << 64) if v >= (1 << 63) else v
             for v in vals.ravel()], dtype=object) \
            .reshape(vals.shape)
        bits, pos, vals = broadcast("bitset", [bits, pos, vals])
        out = np.empty(bits.shape, dtype=object)
        for idx in np.ndindex(bits.shape) if bits.size else []:
            p, v = int(pos[idx]), int(vals[idx])
            if not 1 <= p <= width:
                err("bitset", f"شمارهٔ بیت میان 1 و {width} است")
            # documented: any nonzero value sets the bit
            out[idx] = (int(bits[idx]) | (1 << (p - 1))) if v \
                else (int(bits[idx]) & ~(1 << (p - 1)))
        return result(out, width, signed, out_class)

    # ------------------------------------------------ dec2*
    DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    def dec_flat(name, value, trunc):
        """(signed ints column-major, per-element two's-complement
        width or None) for dec2*; mirrors core _dec2_flatten."""
        cls = class_of(value)
        if cls is None:
            err(name, "ورودی عددی صحیح می‌خواهد")
        arr = unwrap(value)
        conv = []
        if cls == "logical":
            conv = [(int(bool(v)), None) for v in arr.ravel()]
        elif cls in TYPES:
            width = TYPES[cls][0]
            conv = [(int(v), width if int(v) < 0 else None)
                    for v in arr.ravel()]
        else:
            if np.iscomplexobj(arr) and np.any(arr.imag != 0):
                err(name, "ورودی مختلط نیست")
            farr = np.asarray(arr.real if np.iscomplexobj(arr) else arr,
                              dtype=float)
            if farr.size and not np.all(np.isfinite(farr)):
                err(name, "ورودی باید متناهی باشد")
            for v in farr.ravel():
                f = float(v)
                if not trunc and f != round(f):
                    err(name, "ورودی باید عدد صحیح باشد")
                iv = int(f)
                if iv >= (1 << 64) or iv < -(1 << 63):
                    err(name, "مقدار بیرون از بازهٔ مجاز است")
                if iv < 0:
                    if not trunc:
                        err(name, "ورودی نامنفی می‌خواهد")
                    w = next(w for w in (8, 16, 32, 64)
                             if iv >= -(1 << (w - 1)))
                else:
                    w = None
                conv.append((iv, w))
        if arr.ndim == 2 and arr.size:
            rows, cols = arr.shape
            grid = [conv[i * cols:(i + 1) * cols] for i in range(rows)]
            conv = [grid[i][j] for j in range(cols) for i in range(rows)]
        return [c[0] for c in conv], [c[1] for c in conv]

    def make_dec2(name, fixed_base=None):
        def run(it, a):
            if fixed_base is None:
                if len(a) not in (2, 3):
                    err(name, "dec2base(d, base) یا "
                              "dec2base(d, base, n)")
                base = int_scalar(name, a[1], "مبنا")
                rest = a[2:]
            else:
                if len(a) not in (1, 2):
                    err(name, f"{name}(d) یا {name}(d, n)")
                base, rest = fixed_base, a[1:]
            if not 2 <= base <= 36:
                err(name, "مبنا میان 2 و 36 است")
            min_width = int_scalar(name, rest[0], "پهنای n") \
                if rest else 1
            if min_width < 0:
                err(name, "پهنای n دست‌کم 0 است")
            # exact ints: typed 64-bit values never pass through
            # double, and a double >= 2^64 is an error (D4);
            # dec2bin/dec2hex list char in Data Types and read it
            # by code point (fuzz1277 D02), dec2base does not.
            # Issues #31/#32: several values give a char matrix,
            # negatives convert in two's complement, fractions
            # truncate (dec2bin/dec2hex only).
            src = _mr._char_codes(a[0]) \
                if fixed_base is not None else None
            flat, widths = dec_flat(
                name, src if src is not None else a[0],
                fixed_base is not None)
            texts, naturals = [], []
            for v, w in zip(flat, widths):
                if v < 0:
                    mag = v % (1 << w)
                    natural = w if base == 2 else w // 4
                else:
                    mag, natural = v, None
                digits = "0" if mag == 0 else ""
                m = mag
                while m:
                    digits = DIGITS[m % base] + digits
                    m //= base
                texts.append(digits)
                naturals.append(natural if natural is not None
                                else len(digits))
            if not texts:
                return ""
            width = max([min_width] + naturals)
            texts = [t.rjust(width, "0") for t in texts]
            if len(texts) == 1:
                return texts[0]
            return _mr.CharArray(texts)
        return run

    def base2dec(it, a):
        # D5 class: a non-integer base was truncated by the core
        if len(a) == 2:
            base = int_scalar("base2dec", a[1], "مبنا")
            if not 2 <= base <= 36:
                err("base2dec", "مبنا میان 2 و 36 است")
        return ORIG["base2dec"](it, a)

    # --------------------------------- exact 64-bit conversion
    def convert64(tname, v):
        lo, hi = (-(1 << 63), (1 << 63) - 1) if tname == "int64" \
            else (0, (1 << 64) - 1)
        arr = unwrap(v)
        out = np.empty(arr.shape, dtype=np.dtype(tname))
        for idx in np.ndindex(arr.shape) if arr.size else []:
            x = arr[idx]
            if arr.dtype.kind in "iub":
                r = int(x)
            else:
                f = float(np.real(x))
                if math.isnan(f):
                    r = 0
                elif math.isinf(f):
                    r = hi if f > 0 else lo
                else:
                    frac, whole = math.modf(f)
                    r = int(whole)
                    if abs(frac) >= 0.5:
                        r += 1 if f > 0 else -1
            out[idx] = min(hi, max(lo, r))
        return out

    def convertible(v):
        v = unwrap(v)
        return type(v) is np.ndarray and v.dtype.kind in "fiubc"

    def make_convert64(tname):
        def run(it, a):
            if len(a) == 1 and convertible(a[0]):
                return convert64(tname, a[0])
            return ORIG[tname](it, a)
        return run

    def cast(it, a):
        tname = None
        if len(a) == 2 and text_of(a[1]) is not None:
            tname = text_of(a[1]).strip().lower()
        elif len(a) == 3 and (text_of(a[1]) or "").strip() \
                .lower() == "like":
            tname = class_of(a[2])
        if tname in ("int64", "uint64") and convertible(a[0]):
            return convert64(tname, a[0])
        return ORIG["cast"](it, a)

    def entry(name, fn, note):
        help_text = HELP.get(name)
        help_text = help_text + "\n" + note if help_text else note
        return (fn, help_text, ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, "بیتی"))

    return {
        "bitand": entry(
            "bitand", make_pair("bitand"),
            "ورودی صحیح کلاس و پهنای خود را نگه می‌دارد و "
            "logical با logical، logical می‌دهد."),
        "bitor": entry(
            "bitor", make_pair("bitor"),
            "ورودی صحیح کلاس و پهنای خود را نگه می‌دارد و "
            "logical با logical، logical می‌دهد."),
        "bitxor": entry(
            "bitxor", make_pair("bitxor"),
            "ورودی صحیح کلاس و پهنای خود را نگه می‌دارد و "
            "logical با logical، logical می‌دهد."),
        "bitshift": entry(
            "bitshift", bitshift,
            "خروجی هم‌کلاس A است؛ bitshift(uint8(1),8) "
            "برابر uint8 صفر است."),
        "bitcmp": entry(
            "bitcmp", bitcmp,
            "خروجی هم‌کلاس A است؛ n عدد صحیح میان 1 و پهنای "
            "نوع است و پیش از نوع فرضی می‌آید."),
        "bitget": entry(
            "bitget", bitget,
            "خروجی هم‌کلاس A است و شمارهٔ بیت میان 1 و "
            "پهنای نوع است."),
        "bitset": entry(
            "bitset", bitset,
            "خروجی هم‌کلاس A است و شمارهٔ بیت میان 1 و "
            "پهنای نوع است؛ هر مقدار ناصفر بیت را یک می‌کند."),
        "dec2bin": entry(
            "dec2bin", make_dec2("dec2bin", 2),
            "n عدد صحیح نامنفی است (0 یعنی به‌اندازهٔ "
            "لازم)؛ منفی‌ها مکمل دو، کسری‌ها بریده و چند "
            "مقدار ماتریس نویسه‌ای می‌شوند؛ double باید "
            "کمتر از 2^64 باشد، پیچش خاموش نیست."),
        "dec2hex": entry(
            "dec2hex", make_dec2("dec2hex", 16),
            "n عدد صحیح نامنفی است؛ منفی‌ها مکمل دو، "
            "کسری‌ها بریده و چند مقدار ماتریس نویسه‌ای "
            "می‌شوند؛ double باید کمتر از 2^64 باشد."),
        "dec2base": entry(
            "dec2base", make_dec2("dec2base"),
            "مبنا و n عدد صحیح‌اند (n می‌تواند 0 باشد)؛ "
            "چند مقدار ماتریس نویسه‌ای می‌شوند و double "
            "باید کمتر از 2^64 باشد."),
        "base2dec": entry(
            "base2dec", base2dec,
            "مبنا عدد صحیح میان 2 و 36 است."),
        "int64": entry(
            "int64", make_convert64("int64"),
            "بدل‌کردن دقیق است: int64(9007199254740991) "
            "همان مقدار را می‌دهد."),
        "uint64": entry(
            "uint64", make_convert64("uint64"),
            "بدل‌کردن دقیق است: uint64(9007199254740991) "
            "همان مقدار را می‌دهد."),
        "cast": entry(
            "cast", cast,
            "بدل‌کردن به int64 و uint64 دقیق است و از "
            "double گرد نمی‌شود."),
    }
