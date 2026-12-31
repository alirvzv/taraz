# -*- coding: utf-8 -*-
"""گام ۱۲۱۷ — بستن رده‌های رشته و متن fuzz1211 (لاین ۱ سازگاری).

شاهد پیش از اصلاح (همان اسکریپت fuzz/fuzz1211.py، بذر
12111211، روی همین ماشین): ۱٬۲۴۵ مورد، ۲٬۱۲۸ عنصر، ۲۰۵
ناهمخوانی در پنج ردهٔ D01 تا D05. mr.py دست نخورد؛ همه‌چیز
در این فایل است.

- D01: insertBefore/insertAfter با الگوی متنی در **هر** رخداد
  درج می‌کنند (سند MathWorks)، نه فقط نخستین. صورت موقعیتی
  عددی عیناً به نسخهٔ پیشین (ext_phase367) سپرده می‌شود.
  الگوی pattern نیز پذیرفته است (درج در هر تطابق).
- D02: str2double متن مختلط ('123 + 45i'، '2.7i - 3.14'،
  '40.43j'، '3 + i') و جداکنندهٔ هزارگان معتبر
  ('1,200.34') را می‌خواند. ویرگولِ بی‌گروه‌بندی هزارگان
  ('1,2') همچنان NaN است؛ ویرگول کورکورانه زدوده نمی‌شود.
  شکل سلولی/رشته‌ای و missing چون هسته می‌ماند و ورودی
  غیرمتنی به هسته سپرده می‌شود.
- D03: char(s1,s2,...)، char(cellstr)، char(string array) و
  char(ماتریس عددی) ماتریس نویسه‌ای فضای‌پرشده می‌سازند:
  CharArray هسته (گام ۱۰۶۱) با سطرهای پدشده، چنان‌که
  size و cellstr و class درست‌اند. صورت‌های تک‌ورودی دیگر
  (datetime و categorical و مانندشان) به نسخهٔ پیشین
  (ext_compat1109) سپرده می‌شود. توجه شاهد: norm در
  fuzz1211 هر str را همان برمی‌گرداند و CharArray زیرکلاس
  str با مقدار سطر نخست است، پس اوراکل آن فازر سطرهای
  بعدی را نمی‌بیند و D03 در شمارشش می‌ماند، هرچند
  معناشناسی بسته شده است؛ اصلاح norm با مالک فازر است.
- D04: append متن‌ها را می‌چسباند: append(str1,...,strN) با
  گسترش اسکالر عنصرعنصر؛ خروجی رشته‌ای اگر ورودی رشته‌ای
  باشد، سلولی اگر سلولی باشد وگرنه نویسه‌ای (ماتریس
  نویسه‌ای سطرسطر). append سامانه‌های کنترلی دست نخورد.
- D05: سازنده‌های pattern (digitsPattern و lettersPattern و
  whitespacePattern و alphanumericsPattern و
  wildcardPattern، با صورت‌های n و min,max) و
  unicode2native/native2unicode افزوده شدند.
  class(pat) برابر 'pattern' و isa(pat,'pattern') راست
  است و pattern در contains/count/extract/erase/replace/
  split/startsWith/endsWith/matches و insertBefore/After
  کار می‌کند. ترکیب patternها (+ و optionalPattern و
  مانندشان) هنوز نیست و صریح ثبت می‌شود.

گام ۱۳۳۲ (لاین ۴ فازینگ، ردهٔ D03 از fuzz1320): مرز pattern در
extractBefore و extractAfter و extractBetween و eraseBetween و
replaceBetween و strip پذیرفته شد (سند MathWorks؛ مرز pattern از
R2020b). رهگیری فقط وقتی pattern در جای مرز باشد فعال می‌شود و
هر صورت دیگر عیناً به زنجیرهٔ موجود سپرده می‌شود؛ pattern
سازنده‌های گام ۱۳۲۶ (ext_fuzz1326) هم با نشان خودش شناخته
می‌شود. extractBetween با مرز pattern همهٔ جفت‌ها را ستونی
می‌دهد (رشته‌ای برای ورودی رشته‌ای، سلولی برای نویسه‌ای، چنان‌که
سند می‌گوید)؛ صورت مرز متنی آن (D04) و strip بی-pattern دست
نخوردند. شاهد: fuzz/fuzz1332.py.

چرا رهگیری call_named: ترتیب بارگذاری ext الفبایی است و
ext_compat1217 پیش از مالکان بعدی append
(ext_compat333/493/541/605) و class (تا ext_compat769)
می‌نشیند؛ ثبت سادهٔ append با need(2,2) در ext_compat605
برای بیش از دو ورودی پیش از تفویض می‌میرد. پس append
متنی و class/isa/isobject روی pattern و توابع متنیِ
patternدار در نقطهٔ فراخوانی رهگیری می‌شوند (سابقه:
ext_compat_opt1147r) و هرچه دیگر عیناً به زنجیرهٔ موجود
سپرده می‌شود؛ تابع کاربر هم‌نام هرگز رهگیری نمی‌شود.
وابستگی تازه‌ای نیست.
"""
import re

import mr as _mr

_DELEGATE = object()
_NUM = r"(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?|inf|nan"
_GROUPED = re.compile(r"(?<![\d.,])\d{1,3}(?:,\d{3})+(?![\d,])")
_REAL_RE = re.compile(rf"^[+-]?(?:{_NUM})$", re.IGNORECASE)
_IMAG_RE = re.compile(
    rf"^(?P<sign>[+-]?)\s*(?P<coef>{_NUM})?\s*[ij]$",
    re.IGNORECASE)
_COMPLEX_RE = re.compile(
    rf"^(?P<real>[+-]?(?:{_NUM}))\s*(?P<sign>[+-])\s*"
    rf"(?P<coef>{_NUM})?\s*[ij]$", re.IGNORECASE)
_COMPLEX_REV_RE = re.compile(
    rf"^(?P<isign>[+-]?)\s*(?P<coef>{_NUM})?\s*[ij]\s*"
    rf"(?P<sign>[+-])\s*(?P<real>{_NUM})$", re.IGNORECASE)
_ENCODINGS = {
    "": "utf-8", "utf-8": "utf-8", "utf8": "utf-8",
    "utf-16": "utf-16-le", "utf-16le": "utf-16-le",
    "utf-16be": "utf-16-be", "utf-32": "utf-32-le",
    "utf-32le": "utf-32-le", "utf-32be": "utf-32-be",
    "us-ascii": "ascii", "ascii": "ascii",
    "iso-8859-1": "latin-1", "latin1": "latin-1",
    "windows-1252": "cp1252", "shift_jis": "shift_jis",
    "shift-jis": "shift_jis",
}


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    StructArray = H["StructArray"]
    ORIG = dict(_mr.BUILTINS)
    CAT = "متن و رشته"

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # ------------------------------------------------ pattern
    class PatternObject(StructArray):
        """MATLAB pattern value (struct-backed, like phytree
        in ext_compat585): regex fragment plus description.
        class()/isa() are intercepted below, since the class
        chain would otherwise name it 'struct'."""

        def __init__(self, regex, desc):
            super().__init__([], [[{}]])
            self.regex = regex
            self.desc = desc

    _PATTERN_BASES = {
        "digitsPattern": ("[0-9]", "digits"),
        "lettersPattern": (r"[^\W\d_]", "letters"),
        "whitespacePattern": (r"\s", "whitespace"),
        "alphanumericsPattern": (r"[^\W_]", "alphanumerics"),
    }

    def pattern_bounds(name, a, default):
        """(lo, hi) for a pattern constructor; hi None = Inf.

        غلام (گام ۱۳۹۴): کران‌ها یک جا خوانده می‌شوند تا
        wildcardPattern و بقیهٔ سازنده‌ها یک معناشناسی داشته
        باشند؛ max=Inf مستند است و پیش‌تر در digitsPattern(1,inf)
        ‏OverflowError خام می‌داد."""
        if len(a) == 0:
            return default
        if len(a) > 2:
            err(name, f"{name}، {name}(n) یا "
                      f"{name}(min,max) است")
        bounds = []
        for i, v in enumerate(a):
            arr = np.asarray(v, dtype=float) \
                if type(v) is np.ndarray else None
            if arr is None or arr.size != 1:
                err(name, "کران باید عدد اسکالر باشد")
            x = float(arr.ravel()[0])
            if x == float("inf") and i == 1:
                bounds.append(None)
            elif x != x or x in (float("inf"), float("-inf")) \
                    or x != int(x) or x < 0:
                err(name, "کران باید عدد صحیح نامنفی باشد"
                          " (فقط max می‌تواند Inf باشد)")
            else:
                bounds.append(int(x))
        if len(bounds) == 1:
            return bounds[0], bounds[0]
        lo, hi = bounds
        if hi is not None and hi < lo:
            err(name, "max از min کوچک‌تر است")
        return lo, hi

    def pattern_regex(base, lo, hi):
        if lo == 0 and hi == 0:
            return "(?:)"
        if lo == 1 and hi is None:
            return base + "+"
        if lo == 0 and hi is None:
            return base + "*"
        if lo == 0 and hi == 1:
            return base + "?"
        if hi is None:
            return f"{base}{{{lo},}}"
        if lo == hi:
            return f"{base}{{{lo}}}"
        return f"{base}{{{lo},{hi}}}"

    def pattern_ctor(name):
        base, word = _PATTERN_BASES[name]

        def fn(it, a):
            lo, hi = pattern_bounds(name, a, (1, None))
            desc = f"{word}Pattern" if not a else \
                f"{name}({lo},{'inf' if hi is None else hi})" \
                if len(a) == 2 else f"{name}({lo})"
            return PatternObject(pattern_regex(base, lo, hi), desc)
        return fn

    def wildcard_pattern(it, a):
        # غلام (گام ۱۳۹۴، D18 از fuzz1320): wildcardPattern لخت
        # دقیقاً یک نویسه است، نه صفر-یا-بیشتر حریصانه؛ صورت‌های
        # (n) و (min,max) هم مستندند و پیش‌تر رد می‌شدند. مصرف‌کننده‌ها
        # همه DOTALL کامپایل می‌کنند، پس '.' خط تازه را هم می‌گیرد.
        lo, hi = pattern_bounds("wildcardPattern", a, (1, 1))
        desc = "wildcardPattern" if not a else \
            f"wildcardPattern({lo},{'inf' if hi is None else hi})" \
            if len(a) == 2 else f"wildcardPattern({lo})"
        return PatternObject(pattern_regex(".", lo, hi), desc)

    # --------------------------------------------- text grids
    def texts(a, name):
        """(grid of str/None, rebuild) as in ext_phase367."""
        if isinstance(a, _mr.CharArray):
            return [[row] for row in a.rows], \
                lambda g: _mr.CharArray(
                    [("" if r[0] is None else r[0]) for r in g]) \
                if len(g) > 1 else \
                (g[0][0] if g and g[0][0] is not None else "")
        if isinstance(a, str):
            return [[a]], lambda g: g[0][0] \
                if g[0][0] is not None else ""
        if isinstance(a, StringArray):
            shape = a.shape
            return [list(r) for r in a.data], \
                lambda g: StringArray(
                    g, ncols=shape[1] if not g else None)
        if isinstance(a, CellArray):
            grid = []
            for row in a.data:
                out = []
                for c in row:
                    ct = text_of(c)
                    if ct is None:
                        err(name, "سلول‌ها باید رشته باشند")
                    out.append(ct)
                grid.append(out)
            shape = a.shape
            return grid, lambda g: CellArray(
                [[("" if x is None else x) for x in row]
                 for row in g],
                ncols=shape[1] if not g else None)
        err(name, "ورودی باید رشته یا سلول رشته‌ای باشد")

    def shape_of(grid):
        return (len(grid), len(grid[0]) if grid else 0)

    def broadcast(grid, shape, name, what):
        gshape = shape_of(grid)
        if gshape == (1, 1):
            return [[grid[0][0]] * shape[1]
                    for _ in range(shape[0])]
        if gshape == shape:
            return grid
        err(name, f"{what} اسکالر یا هم‌اندازهٔ str است "
                  f"({shape[0]}x{shape[1]})")

    def text_grid_arg(a, name, what, shape):
        grid, _ = texts(a, name)
        return broadcast(grid, shape, name, what)

    # ------------------------------------------ D01 insert
    def insert_fn(after):
        name = "insertAfter" if after else "insertBefore"

        def fn(it, a):
            if len(a) != 3 or type(a[1]) is np.ndarray:
                # arity errors and the numeric-position form
                # keep the predecessor's exact behaviour
                return ORIG[name](it, list(a))
            grid, rebuild = texts(a[0], name)
            shape = shape_of(grid)
            news = text_grid_arg(a[2], name, "متن تازه", shape)
            out = []
            if isinstance(a[1], PatternObject):
                rx = re.compile(a[1].regex, re.DOTALL)
                for i, row in enumerate(grid):
                    orow = []
                    for j, s in enumerate(row):
                        new = news[i][j]
                        if s is None or new is None:
                            orow.append(None)
                        elif after:
                            orow.append(rx.sub(
                                lambda m: m.group() + new, s))
                        else:
                            orow.append(rx.sub(
                                lambda m: new + m.group(), s))
                    out.append(orow)
                return rebuild(out)
            pats = text_grid_arg(a[1], name, "الگو", shape)
            for i, row in enumerate(grid):
                orow = []
                for j, s in enumerate(row):
                    pat, new = pats[i][j], news[i][j]
                    if s is None or pat is None or new is None:
                        orow.append(None)
                    elif pat == "":
                        err(name, "الگو باید رشتهٔ ناتهی باشد")
                    elif after:
                        # every occurrence, non-overlapping,
                        # as documented (D01)
                        orow.append(s.replace(pat, pat + new))
                    else:
                        orow.append(s.replace(pat, new + pat))
                out.append(orow)
            return rebuild(out)
        return fn

    # --------------------------------------- D02 str2double
    def parse_number(t):
        """float/complex or NaN, MATLAB str2double text."""
        if t is None:
            return float("nan")
        s = t.strip()
        if not s:
            return float("nan")
        s = _GROUPED.sub(lambda m: m.group().replace(",", ""), s)
        if "," in s:
            return float("nan")
        if _REAL_RE.match(s):
            return float(s.replace(" ", ""))
        m = _IMAG_RE.match(s)
        if m:
            coef = float(m.group("coef")) \
                if m.group("coef") else 1.0
            if m.group("sign") == "-":
                coef = -coef
            return complex(0.0, coef)
        m = _COMPLEX_RE.match(s)
        if m:
            coef = float(m.group("coef")) \
                if m.group("coef") else 1.0
            if m.group("sign") == "-":
                coef = -coef
            return complex(float(m.group("real")), coef)
        m = _COMPLEX_REV_RE.match(s)
        if m:
            coef = float(m.group("coef")) \
                if m.group("coef") else 1.0
            if m.group("isign") == "-":
                coef = -coef
            real = float(m.group("real"))
            if m.group("sign") == "-":
                real = -real
            return complex(real, coef)
        return float("nan")

    def str2double1217(it, a):
        if len(a) != 1:
            return ORIG["str2double"](it, list(a))
        v = a[0]
        if isinstance(v, _mr.CharArray):
            shape = (len(v.rows), 1)
            texts_flat = list(v.rows)
        elif isinstance(v, str):
            shape, texts_flat = (1, 1), [v]
        elif isinstance(v, StringArray):
            shape = v.shape
            texts_flat = v.flat_column_major()
        elif isinstance(v, CellArray) and all(
                text_of(x) is not None
                for x in v.flat_column_major()):
            shape = v.shape
            texts_flat = [text_of(x)
                          for x in v.flat_column_major()]
        else:
            return ORIG["str2double"](it, list(a))
        vals = [parse_number(t) for t in texts_flat]
        if not vals:
            return np.empty(shape)
        dtype = complex if any(
            isinstance(x, complex) for x in vals) else float
        return np.array(vals, dtype=dtype).reshape(
            shape, order="F")

    # --------------------------------------------- D03 char
    def char_rows(v):
        """Rows of text for char construction, or None when
        the predecessor owns this input kind."""
        if isinstance(v, _mr.CharArray):
            return list(v.rows)
        if isinstance(v, str):
            return [v]
        if isinstance(v, StringArray):
            if any(x is None for x in v.flat_column_major()):
                err("char", "missing به char بدل نمی‌شود")
            return list(v.flat_column_major())
        if isinstance(v, CellArray):
            rows = []
            for x in v.flat_column_major():
                t = text_of(x)
                if t is None:
                    return None
                rows.append(t)
            return rows
        if type(v) is np.ndarray and v.ndim == 2:
            if v.size == 0:
                return [""]
            if np.iscomplexobj(v):
                err("char", "عدد مختلط char نمی‌شود")
            rows = []
            for row in v:
                chars = []
                for x in row:
                    try:
                        chars.append(chr(int(x)))
                    except (ValueError, OverflowError):
                        err("char", "کد نویسه بیرون از بازه است")
                rows.append("".join(chars))
            return rows
        return None

    def char1217(it, a):
        if not a:
            err("char", "char یک یا چند ورودی می‌گیرد: "
                        "char(x) یا char(s1,s2,...)")
        all_rows = []
        for v in a:
            rows = char_rows(v)
            if rows is None:
                if len(a) == 1:
                    return ORIG["char"](it, list(a))
                err("char", "هر ورودی char باید متن، سلول "
                            "رشته‌ای یا ماتریس عددی باشد")
            all_rows.extend(rows)
        if len(all_rows) == 1:
            return all_rows[0]
        if not all_rows:
            return ""
        return _mr.CharArray(all_rows)

    # ------------------------------------------- D04 append
    def is_text_operand(v):
        if isinstance(v, (str, StringArray)):
            return True
        return isinstance(v, CellArray) and all(
            text_of(x) is not None
            for x in v.flat_column_major())

    def append_text(a):
        grids = []
        kind = "char"
        for v in a:
            if isinstance(v, StringArray):
                kind = "string"
            elif isinstance(v, CellArray) and kind == "char":
                kind = "cell"
            grid, _ = texts(v, "append")
            grids.append(grid)
        shape = (1, 1)
        for grid in grids:
            gs = shape_of(grid)
            rows = gs[0] if shape[0] == 1 else shape[0]
            cols = gs[1] if shape[1] == 1 else shape[1]
            if gs[0] not in (1, rows) or gs[1] not in (1, cols):
                err("append", "ابعاد ورودی‌ها با هم نمی‌خواند")
            shape = (rows, cols)
        grids = [broadcast(g, shape, "append", "ورودی")
                 for g in grids]
        out = []
        for i in range(shape[0]):
            orow = []
            for j in range(shape[1]):
                parts = [g[i][j] for g in grids]
                orow.append(None if any(p is None for p in parts)
                            else "".join(parts))
            out.append(orow)
        if kind == "string":
            return StringArray(out)
        if kind == "cell":
            return CellArray(
                [[("" if x is None else x) for x in row]
                 for row in out])
        if shape == (1, 1):
            return out[0][0] if out[0][0] is not None else ""
        return _mr.CharArray(
            [row[0] if row[0] is not None else ""
             for row in out])

    # ------------------------------- D05 unicode conversion
    def encoding_of(name, a, idx):
        if len(a) <= idx:
            return "utf-8"
        t = text_of(a[idx])
        if t is None or t.lower() not in _ENCODINGS:
            err(name, "کدگذاری شناخته‌شده نیست: "
                      + (t if t is not None else "?"))
        return _ENCODINGS[t.lower()]

    def unicode2native1217(it, a):
        if not a or len(a) > 2:
            err("unicode2native", "unicode2native(str) یا "
                                  "unicode2native(str,encoding)")
        enc = encoding_of("unicode2native", a, 1)
        v = a[0]
        t = text_of(v)
        if t is not None:
            data = t.encode(enc, errors="replace")
            return np.array([list(data)], dtype=np.uint8) \
                .reshape(1, len(data))
        if isinstance(v, (StringArray, CellArray)):
            grid, _ = texts(v, "unicode2native")

            def cell_bytes(x):
                data = (x or "").encode(enc, errors="replace")
                return np.array([list(data)], dtype=np.uint8) \
                    .reshape(1, len(data))

            return CellArray(
                [[cell_bytes(x) for x in row] for row in grid])
        err("unicode2native", "ورودی باید متن باشد")

    def native2unicode1217(it, a):
        if not a or len(a) > 2:
            err("native2unicode", "native2unicode(bytes) یا "
                                  "native2unicode(bytes,encoding)")
        enc = encoding_of("native2unicode", a, 1)

        def decode(v):
            if type(v) is not np.ndarray or v.ndim != 2 \
                    or np.iscomplexobj(v):
                err("native2unicode",
                    "ورودی باید آرایهٔ عددی بایت‌ها باشد")
            vals = [float(x) for x in v.ravel(order="F")]
            if any(x != int(x) or x < 0 or x > 255
                   for x in vals):
                err("native2unicode",
                    "بایت‌ها عدد صحیح میان ۰ و ۲۵۵ باشند")
            return bytes(int(x) for x in vals).decode(
                enc, errors="replace")

        if isinstance(a[0], CellArray):
            return CellArray(
                [[decode(x) for x in row] for row in a[0].data])
        return decode(a[0])

    # ------------------------- pattern text functions (patch)
    def pattern_text_fn(name, a):
        """contains/count/extract/erase/replace/split/
        startsWith/endsWith/matches with a pattern argument;
        _DELEGATE when no pattern is present."""
        pat_at = 1
        if len(a) <= pat_at or not isinstance(
                a[pat_at], PatternObject):
            return _DELEGATE
        rx = re.compile(a[pat_at].regex, re.DOTALL)
        grid, rebuild = texts(a[0], name)
        shape = shape_of(grid)
        if name == "replace":
            if len(a) != 3:
                err(name, "replace(str,pattern,new) است")
            news = text_grid_arg(a[2], name, "متن تازه", shape)
            return rebuild(
                [[None if s is None or news[i][j] is None
                  else rx.sub(news[i][j].replace("\\", "\\\\"),
                              s)
                  for j, s in enumerate(row)]
                 for i, row in enumerate(grid)])
        if len(a) != 2:
            return _DELEGATE
        if name == "erase":
            return rebuild(
                [[None if s is None else rx.sub("", s)
                  for s in row] for row in grid])
        if name in ("contains", "startsWith", "endsWith",
                    "matches", "count"):
            def one(s):
                if s is None:
                    return float("nan") if name == "count" \
                        else False
                if name == "contains":
                    return rx.search(s) is not None
                if name == "startsWith":
                    return rx.match(s) is not None
                if name == "endsWith":
                    return any(m.end() == len(s)
                               for m in rx.finditer(s))
                if name == "matches":
                    return rx.fullmatch(s) is not None
                return float(len(rx.findall(s)))
            rows = [[one(s) for s in row] for row in grid]
            if name == "count":
                return np.array(rows, dtype=float).reshape(shape)
            return np.array(rows, dtype=bool).reshape(shape)
        if name in ("extract", "split"):
            if shape != (1, 1):
                err(name, f"{name} با pattern روی متن اسکالر "
                          "است")
            s = grid[0][0]
            if s is None:
                parts = [None]
            elif name == "extract":
                parts = [m.group() for m in rx.finditer(s)]
            else:
                parts = rx.split(s)
            if isinstance(a[0], StringArray):
                return StringArray([[p] for p in parts])
            return CellArray(
                [[("" if p is None else p)] for p in parts])
        return _DELEGATE

    # --------------------- D03 pattern boundaries (1332)
    def is_pattern(v):
        return isinstance(v, PatternObject) or (
            isinstance(v, StructArray)
            and getattr(v, "_taraz_pattern1326", False)
            and isinstance(getattr(v, "regex", None), str))

    def boundary_rx(name, v):
        """Compiled boundary: pattern, or literal text."""
        if is_pattern(v):
            return re.compile(v.regex, re.DOTALL)
        t = text_of(v)
        if t is None or t == "":
            err(name, "مرز باید pattern یا متن ناتهی باشد")
        return re.compile(re.escape(t), re.DOTALL)

    def boundaries_opt(name, a, idx):
        if len(a) == idx:
            return False
        key, val = text_of(a[idx]), text_of(a[idx + 1])
        if key is None or key.lower() != "boundaries" \
                or val is None or val.lower() not in (
                    "inclusive", "exclusive"):
            err(name, "'Boundaries' یکی از 'inclusive' و "
                      "'exclusive' است")
        return val.lower() == "inclusive"

    def between_pairs(s, rx_lo, rx_hi):
        """(lo_match, hi_match) non-overlapping pairs."""
        pairs, pos = [], 0
        while pos <= len(s):
            m1 = rx_lo.search(s, pos)
            if m1 is None:
                break
            m2 = rx_hi.search(s, m1.end())
            if m2 is None:
                break
            pairs.append((m1, m2))
            pos = m2.end()
            if pos == m1.start() and pos < len(s):
                pos += 1        # zero-width pair: progress
        return pairs

    def pattern_boundary_fn(name, a):
        """extractBefore/After/Between, eraseBetween,
        replaceBetween and strip with a pattern boundary;
        _DELEGATE when no pattern sits in a boundary slot,
        so every existing form keeps its exact behaviour."""
        if name in ("extractBefore", "extractAfter"):
            if len(a) != 2 or not is_pattern(a[1]):
                return _DELEGATE
            rx = boundary_rx(name, a[1])
            grid, rebuild = texts(a[0], name)
            after = name == "extractAfter"
            out = []
            for row in grid:
                orow = []
                for s in row:
                    if s is None:
                        orow.append(None)
                        continue
                    m = rx.search(s)
                    if m is None:
                        orow.append("")
                    elif after:
                        orow.append(s[m.end():])
                    else:
                        orow.append(s[:m.start()])
                out.append(orow)
            return rebuild(out)
        if name == "strip":
            side, pat = "both", None
            if len(a) == 2 and is_pattern(a[1]):
                pat = a[1]
            elif len(a) == 3 and is_pattern(a[2]):
                t = text_of(a[1])
                if t is None or t.lower() not in (
                        "left", "right", "both"):
                    err(name, "side یکی از 'left' و 'right' "
                              "و 'both' است")
                side, pat = t.lower(), a[2]
            else:
                return _DELEGATE
            rx = boundary_rx(name, pat)
            grid, rebuild = texts(a[0], name)

            def strip_one(s):
                if s is None:
                    return None
                if side in ("left", "both"):
                    while True:
                        m = rx.match(s)
                        if m is None or m.end() == 0:
                            break
                        s = s[m.end():]
                if side in ("right", "both"):
                    while s:
                        hit = None
                        for i in range(len(s)):
                            m = rx.match(s, i)
                            if m is not None \
                                    and m.end() == len(s):
                                hit = i     # longest suffix
                                break
                        if hit is None:
                            break
                        s = s[:hit]
                return s
            return rebuild([[strip_one(s) for s in row]
                            for row in grid])
        if name == "extractBetween":
            if len(a) not in (3, 5) or not (
                    is_pattern(a[1]) or is_pattern(a[2])):
                return _DELEGATE
            inclusive = boundaries_opt(name, a, 3)
            rx_lo = boundary_rx(name, a[1])
            rx_hi = boundary_rx(name, a[2])
            grid, _ = texts(a[0], name)
            shape = shape_of(grid)
            per = []
            for row in grid:
                for s in row:
                    if s is None:
                        per.append([None])
                        continue
                    vals = [
                        s[m1.start():m2.end()] if inclusive
                        else s[m1.end():m2.start()]
                        for m1, m2 in between_pairs(
                            s, rx_lo, rx_hi)]
                    per.append(vals if vals else [""])
            if shape == (1, 1):
                rows = [[v] for v in per[0]]
            elif all(len(v) == 1 for v in per):
                rows = [[per[i * shape[1] + j][0]
                         for j in range(shape[1])]
                        for i in range(shape[0])]
            else:
                err(name, "extractBetween با مرز pattern روی "
                          "آرایه فقط وقتی هر عنصر یک تطابق "
                          "داشته باشد پشتیبانی می‌شود")
            if isinstance(a[0], StringArray):
                return StringArray(rows)
            return CellArray(
                [[("" if v is None else v) for v in row]
                 for row in rows])
        if name in ("eraseBetween", "replaceBetween"):
            has_new = name == "replaceBetween"
            need = 4 if has_new else 3
            if len(a) not in (need, need + 2) or not (
                    is_pattern(a[1]) or is_pattern(a[2])):
                return _DELEGATE
            inclusive = boundaries_opt(name, a, need)
            rx_lo = boundary_rx(name, a[1])
            rx_hi = boundary_rx(name, a[2])
            grid, rebuild = texts(a[0], name)
            shape = shape_of(grid)
            if has_new:
                news = text_grid_arg(a[3], name, "متن تازه",
                                     shape)
            else:
                news = [[""] * shape[1]
                        for _ in range(shape[0])]
            out = []
            for i, row in enumerate(grid):
                orow = []
                for j, s in enumerate(row):
                    new = news[i][j]
                    if s is None or new is None:
                        orow.append(None)
                        continue
                    parts, pos = [], 0
                    for m1, m2 in between_pairs(
                            s, rx_lo, rx_hi):
                        if inclusive:
                            parts.append(s[pos:m1.start()])
                            parts.append(new)
                        else:
                            parts.append(s[pos:m1.end()])
                            parts.append(new)
                            parts.append(
                                s[m2.start():m2.end()])
                        pos = m2.end()
                    parts.append(s[pos:])
                    orow.append("".join(parts))
                out.append(orow)
            return rebuild(out)
        return _DELEGATE

    # ------------------------------------------------- patch
    def intercept(name, a, requested):
        if requested > 1:
            return _DELEGATE
        if name == "append":
            if a and all(is_text_operand(v) for v in a):
                return append_text(a)
            return _DELEGATE
        if name == "class" and len(a) == 1 and isinstance(
                a[0], PatternObject):
            return "pattern"
        if name == "isa" and len(a) == 2 and isinstance(
                a[0], PatternObject):
            t = text_of(a[1])
            if t is None:
                return _DELEGATE
            return np.array([[t == "pattern"]], dtype=bool)
        if name == "isobject" and len(a) == 1 and isinstance(
                a[0], PatternObject):
            return np.array([[True]], dtype=bool)
        if name in ("contains", "count", "extract", "erase",
                    "replace", "split", "startsWith",
                    "endsWith", "matches"):
            return pattern_text_fn(name, a)
        if name in ("extractBefore", "extractAfter",
                    "extractBetween", "eraseBetween",
                    "replaceBetween", "strip"):
            return pattern_boundary_fn(name, a)
        return _DELEGATE

    def install_patches():
        if getattr(_mr, "_compat1217_installed", False):
            return
        _mr._compat1217_installed = True
        Interp = _mr.Interpreter
        orig_call_named = Interp.call_named
        watched = ("append", "class", "isa", "isobject",
                   "contains", "count", "extract", "erase",
                   "replace", "split", "startsWith",
                   "endsWith", "matches", "extractBefore",
                   "extractAfter", "extractBetween",
                   "eraseBetween", "replaceBetween", "strip")

        def call_named(self, name, args, requested=1):
            if name in watched \
                    and name not in self.functions \
                    and name not in self.classes \
                    and self._find_nested(name) is None \
                    and self._find_plain_cached(name) is None:
                out = intercept(name, list(args), requested)
                if out is not _DELEGATE:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

        # Bare pattern constructors (class(digitsPattern))
        # are zero-argument calls in MATLAB; the core bare
        # list is fixed in mr.py and arity (0,1) would reject
        # lettersPattern(2), so the var node is intercepted
        # here, as ext_compat1124 does for optimset.
        orig_eval = Interp.eval
        bare = {name: pattern_ctor(name)
                for name in _PATTERN_BASES}
        bare["wildcardPattern"] = wildcard_pattern

        def eval_node(self, node):
            if node[0] == "var" and node[1] in bare \
                    and node[1] not in self.env \
                    and node[1] not in self.functions \
                    and node[1] not in self.classes \
                    and self._find_nested(node[1]) is None \
                    and self._find_plain_cached(node[1]) is None:
                return bare[node[1]](self, [])
            return orig_eval(self, node)

        Interp.eval = eval_node

    install_patches()

    def pattern_help(name, word):
        return (f"pat = {name}\n"
                f"الگوی {word} می‌سازد؛ {name}(n) دقیقاً n و "
                f"{name}(min,max) میان min و max. در contains و "
                "extract و replace و insertBefore و مانندشان "
                "کار می‌کند و class آن 'pattern' است.\n"
                f"مثال: extract('a12b3', {name})")

    return {
        "insertBefore": (
            insert_fn(False),
            "s = insertBefore(str, pat, new)\n"
            "درج new پیش از هر رخداد pat؛ pat رشته، موقعیت "
            "عددی یا pattern است. اگر pat یافت نشود متن "
            "دست‌نخورده برمی‌گردد. ورودی سلول رشته‌ای هم "
            "پذیرفته است و همان شکل برمی‌گردد.\n"
            "مثال: s = insertBefore('hello', 'l', 'Q')",
            (3, 1), CAT),
        "insertAfter": (
            insert_fn(True),
            "s = insertAfter(str, pat, new)\n"
            "درج new پس از هر رخداد pat؛ pat رشته، موقعیت "
            "عددی یا pattern است. اگر pat یافت نشود متن "
            "دست‌نخورده برمی‌گردد. ورودی سلول رشته‌ای هم "
            "پذیرفته است و همان شکل برمی‌گردد.\n"
            "مثال: s = insertAfter('hello', 'l', 'Q')",
            (3, 1), CAT),
        "str2double": (
            str2double1217,
            "x = str2double(str)\n"
            "متن عدد را double می‌کند؛ متن مختلط مثل "
            "'123 + 45i' و '2.7i - 3.14' و جداکنندهٔ هزارگان "
            "مثل '1,200.34' هم خوانده می‌شود و متن نامعتبر "
            "NaN است. سلول و آرایهٔ رشته‌ای عنصرعنصر.\n"
            "مثال: x = str2double('1,200.34')",
            (1, 1), CAT),
        "char": (
            char1217,
            "c = char(x) یا c = char(s1,s2,...)\n"
            "ماتریس نویسه‌ای می‌سازد: چند متن، سلول رشته‌ای، "
            "آرایهٔ رشته‌ای و ماتریس عددی کدها هر یک سطرهای "
            "فاصله‌پرشده می‌شوند.\n"
            "مثال: c = char('a', 'bb')",
            (-1, 1), CAT),
        "digitsPattern": (
            pattern_ctor("digitsPattern"),
            pattern_help("digitsPattern", "رقم‌ها"),
            (-1, 1), CAT),
        "lettersPattern": (
            pattern_ctor("lettersPattern"),
            pattern_help("lettersPattern", "حرف‌ها"),
            (-1, 1), CAT),
        "whitespacePattern": (
            pattern_ctor("whitespacePattern"),
            pattern_help("whitespacePattern", "فاصله‌ها"),
            (-1, 1), CAT),
        "alphanumericsPattern": (
            pattern_ctor("alphanumericsPattern"),
            pattern_help("alphanumericsPattern",
                         "حرف و رقم‌ها"),
            (-1, 1), CAT),
        "wildcardPattern": (
            wildcard_pattern,
            "pat = wildcardPattern\n"
            "الگویی که دقیقاً یک نویسه را می‌گیرد؛ "
            "wildcardPattern(n) دقیقاً n و "
            "wildcardPattern(min,max) بین min و max نویسه "
            "(max می‌تواند inf باشد)؛ class آن 'pattern' است.\n"
            "مثال: extract('a12b', wildcardPattern)",
            (-1, 1), CAT),
        "unicode2native": (
            unicode2native1217,
            "b = unicode2native(str, encoding)\n"
            "متن را به بایت‌های uint8 کدگذاری برمی‌گرداند؛ "
            "کدگذاری پیش‌فرض UTF-8 است و UTF-16 و US-ASCII "
            "و ISO-8859-1 هم هست.\n"
            "مثال: b = unicode2native('abc', 'UTF-8')",
            (-1, 1), CAT),
        "native2unicode": (
            native2unicode1217,
            "s = native2unicode(bytes, encoding)\n"
            "بایت‌های عددی را با کدگذاری به متن برمی‌گرداند؛ "
            "کدگذاری پیش‌فرض UTF-8 است.\n"
            "مثال: s = native2unicode([97 98], 'UTF-8')",
            (-1, 1), CAT),
    }
