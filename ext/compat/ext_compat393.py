"""Plan-2 step 393 (Lane 1): elementary-math defects D1-D5 of
fuzz390-fa.md (1377/53667 elements mismatched before).  Each
defect checked against the documented MathWorks contract
catalogued there; forms already exact delegate to the captured
original.  No new builtin names.  One minimal mr.py hook:
realmax/realmin/flintmax join the bare-name zero-input list
(beside eps/bitmax), because their arity becomes (-1, 1) for
the optional type argument and bare x = realmax; must keep
working (the step-385 bitmax precedent).

- D1 round(x,n,'significant'|'decimals'): the documented
  three-input form.  'decimals' is exactly the two-input form
  (n digits after the decimal point, negative n left of it).
  'significant' rounds to n significant digits and, per the
  MathWorks page, n must be a positive integer there; ties go
  away from zero like every round form.  Significant rounding
  is done on the exact binary value (decimal.Decimal of the
  double, ROUND_HALF_UP on the magnitude), so round(125,2,
  'significant') is 130, not the banker's 120 a format-based
  rounding would give.  Complex input rounds real and
  imaginary parts separately, as the core does.
- D2 eps/realmax/realmin/flintmax 'single' forms (the
  'double' forms of the last three were missing too):
  eps('single') = 2^-23, realmax('single') = 3.4028235e38,
  realmin('single') = 1.1754944e-38, flintmax('single') =
  2^24, all returned in single precision; the bare and
  'double' forms keep the double values.  eps(x) on a single
  x likewise gives the single spacing.
- D3 round/abs/mod on text leaked raw Python errors
  (AttributeError / UFuncTypeError); they now raise EvalError
  like the other 25 invalid names fuzz390 measured.  Text is
  not numeric anywhere in Taraz (sin('a') already errors), so
  the MATLAB char-code reading is a retained house deviation;
  only the leak is closed.
- D4 tand pole sign: tand(270) gave Inf; the documented exact
  table is tand(90) = Inf, tand(270) = -Inf.  The sign at an
  odd multiple of 90 follows the exact sine there (+1 at
  90 mod 360, -1 at 270 mod 360), so tand(-90) = -Inf and
  tand(-270) = Inf as well.  Exact zeros at 0/180 mod 360
  are returned as +0.
- D5 eps(0) gave eps(1); the documented value is the
  smallest denormal, 4.9406564584124654e-324 (the core mapped
  0 to 1 before spacing).  eps(x) for nonzero x was already
  exact and is unchanged: spacing(|x|).
"""
import math
from decimal import Decimal, ROUND_HALF_UP, localcontext


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    as_array = H["as_array"]
    scalar = H["scalar"]

    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title

    def entry(name, fn, note, arity=None):
        help_text = HELP.get(name)
        help_text = help_text + "\n" + note if help_text else note
        return (fn, help_text,
                arity if arity is not None
                else ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, "ریاضی ابتدایی"))

    def numeric(name, value):
        """Array for a numeric argument; text (and anything
        as_array cannot read as numbers) is an EvalError,
        never a raw Python leak (D3)."""
        if text_of(value) is not None:
            raise EvalError(
                f"{name}: ماتریس عددی می‌خواهد، نه رشته")
        arr = as_array(value)
        if not isinstance(arr, np.ndarray) \
                or arr.dtype.kind not in "biufc":
            raise EvalError(f"{name}: ماتریس عددی می‌خواهد")
        return arr

    # ------------------------------------------------ D1/D3 round
    def round_significant(arr, n):
        def one(v):
            if v == 0.0 or not math.isfinite(v):
                return v
            d = Decimal(abs(v))
            # exponent of the most significant digit
            exp = d.adjusted()
            quantum = Decimal(1).scaleb(exp - n + 1)
            with localcontext() as ctx:
                ctx.prec = max(60, n + 10)
                r = d.quantize(quantum, rounding=ROUND_HALF_UP)
            return math.copysign(float(r), v)

        if np.iscomplexobj(arr):
            flat = [complex(one(z.real), one(z.imag))
                    for z in arr.ravel()]
            return np.array(flat, dtype=complex).reshape(arr.shape)
        flat = [one(float(v)) for v in arr.ravel()]
        return np.array(flat, dtype=float).reshape(arr.shape)

    def round_(it, a):
        if len(a) not in (1, 2, 3, 4, 5):
            raise EvalError(
                "round یک تا پنج ورودی می‌خواهد: "
                "B = round(A, n, 'significant', "
                "TieBreaker=\"even\")")
        if isinstance(a[0], _mr.DurationArray):
            # step 1061 (fuzz1057 D2): round(duration[, unit])
            # is the core's documented form
            return ORIG["round"](it, a)
        numeric("round", a[0])
        # Step 1056: a TieBreaker pair (name=value desugars to
        # 'TieBreaker', direction) is the core's documented
        # form; delegate the whole call, type included.
        if any((text_of(v) or "").strip().lower() == "tiebreaker"
               for v in a[1:]):
            return ORIG["round"](it, a)
        if len(a) < 3:
            return ORIG["round"](it, a)
        if len(a) > 3:
            raise EvalError(
                "round: ورودی چهارم فقط جفت TieBreaker است: "
                "round(A, n, 'significant', TieBreaker=\"even\")")
        kind = text_of(a[2])
        if kind is None or kind.strip().lower() not in (
                "significant", "decimals"):
            raise EvalError(
                "round: نوع گردکردن 'significant' یا "
                "'decimals' است")
        kind = kind.strip().lower()
        n = scalar(a[1])
        if isinstance(n, complex) or not float(n).is_integer():
            raise EvalError("round: n باید عدد صحیح باشد")
        n = int(n)
        if kind == "decimals":
            return ORIG["round"](it, a[:2])
        if n <= 0:
            raise EvalError(
                "round: در 'significant' مقدار n باید عدد "
                "صحیح مثبت باشد")
        return round_significant(as_array(a[0]), n)

    # ------------------------------------------------ D3 abs/mod
    def abs_(it, a):
        if len(a) != 1:
            raise EvalError("abs یک ورودی می‌خواهد: B = abs(A)")
        if isinstance(a[0], _mr.DurationArray):
            # step 1061 (fuzz1057 D2): abs(duration) is core
            return ORIG["abs"](it, a)
        numeric("abs", a[0])
        return ORIG["abs"](it, a)

    def mod(it, a):
        if len(a) != 2:
            raise EvalError(
                "mod دو ورودی می‌خواهد: r = mod(a, b)")
        numeric("mod", a[0])
        numeric("mod", a[1])
        return ORIG["mod"](it, a)

    # --------------------------------------- D2/D5 float constants
    CONSTANTS = {
        "eps": (2.0 ** -52, 2.0 ** -23),
        "realmax": (float(np.finfo(float).max),
                    float(np.finfo(np.float32).max)),
        "realmin": (float(np.finfo(float).tiny),
                    float(np.finfo(np.float32).tiny)),
        "flintmax": (2.0 ** 53, 2.0 ** 24),
    }

    def make_constant(name):
        def run(it, a):
            if len(a) > 1:
                raise EvalError(
                    f"{name} حداکثر یک ورودی می‌گیرد: "
                    f"{name}('single')")
            if a:
                text = text_of(a[0])
                if text is not None:
                    kind = text.strip().lower()
                    if kind not in ("double", "single"):
                        raise EvalError(
                            f"{name}: نوع 'double' یا "
                            f"'single' است")
                    single = kind == "single"
                    return np.array(
                        [[CONSTANTS[name][single]]],
                        dtype=np.float32 if single else float)
                if name != "eps":
                    raise EvalError(
                        f"{name}: ورودی فقط 'double' یا "
                        f"'single' است")
                arr = numeric(name, a[0])
                if np.iscomplexobj(arr):
                    raise EvalError(
                        "eps: ورودی عددی حقیقی می‌خواهد")
                if arr.dtype == np.float32:
                    ax = np.abs(arr)
                    out = np.spacing(ax)
                    out = np.where(
                        ax == 0,
                        np.nextafter(np.float32(0),
                                     np.float32(1)),
                        out).astype(np.float32)
                    return out
                ax = np.abs(arr.astype(float))
                # np.spacing(0) is the smallest denormal (D5);
                # the explicit guard keeps the contract from
                # riding on that, as in ext_fuzz390 spacing.
                out = np.spacing(ax)
                return np.where(ax == 0,
                                np.nextafter(0.0, 1.0), out)
            return np.array([[CONSTANTS[name][0]]], dtype=float)
        return run

    # ------------------------------------------------ D4 tand
    def tand(it, a):
        if len(a) != 1:
            raise EvalError("tand یک ورودی می‌خواهد: y = tand(x)")
        arr = numeric("tand", a[0])
        out = ORIG["tand"](it, a)
        if np.iscomplexobj(arr) or not isinstance(out, np.ndarray):
            return out
        red = np.mod(arr.astype(float), 360.0)
        out = np.array(out, copy=True)
        out = np.where(red == 90.0, np.inf, out)
        out = np.where(red == 270.0, -np.inf, out)
        out = np.where((red == 0.0) | (red == 180.0), 0.0, out)
        return out

    return {
        "round": entry(
            "round", round_,
            "صورت سه‌ورودی round(A, n, 'significant') به n رقم "
            "معنادار و round(A, n, 'decimals') به n رقم پس از "
            "ممیز گرد می‌کند؛ در 'significant' مقدار n صحیح "
            "مثبت است. TieBreaker جهت شکستن تساوی دقیق است: "
            "'fromzero' (پیش‌فرض) و 'tozero' و 'even' و 'odd' "
            "و 'plusinf' و 'minusinf'. مثال: "
            "round(2.5, TieBreaker=\"even\")",
            arity=(-5, 1)),
        "abs": entry(
            "abs", abs_,
            "ورودی رشته‌ای خطاست، نه نشت خام پایتون."),
        "mod": entry(
            "mod", mod,
            "ورودی رشته‌ای خطاست، نه نشت خام پایتون."),
        "eps": entry(
            "eps", make_constant("eps"),
            "eps('single') برابر 2^-23 در دقت single است و "
            "eps(0) کوچک‌ترین دنرمال 5e-324 است. "
            "مثال: eps('single')"),
        "realmax": entry(
            "realmax", make_constant("realmax"),
            "realmax('single') بزرگ‌ترین عدد single و "
            "realmax('double') بزرگ‌ترین عدد double است.",
            arity=(-1, 1)),
        "realmin": entry(
            "realmin", make_constant("realmin"),
            "realmin('single') کوچک‌ترین عدد نرمال مثبت "
            "single و realmin('double') همان در double است.",
            arity=(-1, 1)),
        "flintmax": entry(
            "flintmax", make_constant("flintmax"),
            "flintmax('single') برابر 2^24 و "
            "flintmax('double') برابر 2^53 است.",
            arity=(-1, 1)),
        "tand": entry(
            "tand", tand,
            "در مضرب فرد ۹۰ علامت بی‌نهایت از سینوس دقیق "
            "است: tand(90) = Inf و tand(270) = -Inf."),
    }
