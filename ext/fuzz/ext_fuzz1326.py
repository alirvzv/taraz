# -*- coding: utf-8 -*-
"""گام ۱۳۲۶ — سازنده‌های غایب pattern و textwrap (لاین ۴ فازینگ).

شاهد پیش از اصلاح (fuzz/fuzz1320.py، بذر 13201320): ۱٬۹۵۹ مورد،
۷۱۵ ناهمخوانی در ۱۹ ردهٔ D01 تا D19. این ماژول فقط رده‌هایی را
می‌بندد که مالک ندارند و نام تازه‌اند، چون ثبت ext_fuzz اجازهٔ
override نام موجود ندارد و mr.py مال لاین سازگاری است:

- D02: نه سازندهٔ غایب pattern افزوده شدند:
  characterListPattern و asManyOfPattern و optionalPattern و
  lookAheadBoundary و lookBehindBoundary و textBoundary و
  lineBoundary و regexpPattern و caseSensitivePattern؛ به‌علاوهٔ
  caseInsensitivePattern که در فهرست D02 نبود ولی همان‌قدر غایب
  بود. class آن‌ها 'pattern' و isa آن‌ها راست است و در
  contains/count/extract/erase/replace/split/startsWith/
  endsWith/matches و insertBefore/insertAfter کار می‌کنند.
  ورودی سازنده‌ها می‌تواند pattern موجود ext_compat1217 هم باشد
  (digitsPattern و مانندش، با خواندن .regex آن).
- D16: textwrap افزوده شد (سلول‌رشته‌ای و آرایهٔ رشته‌ای،
  خروجی ستونی همان نوع، شکست حریصانه روی فاصله).

بدهی صریح: این pattern نوع دوم است، جدا از PatternObject
ext_compat1217؛ یکپارچه‌سازی با لاین سازگاری است. ترکیب + و |
(D01) و مرز pattern در extractBefore و مانندش (D03) این‌جا
بسته نشدند و پین ماندند، چون مالکشان ext_compat1217 و
ext_phase367 و هسته‌اند. رهگیری call_named این‌جا فقط رفتار
نوع تازه را فعال می‌کند و برای ورودی‌های موجود هیچ رفتاری را
عوض نمی‌کند (هرچه pattern این ماژول نباشد عیناً سپرده می‌شود).
lookBehindBoundary با پهنای متغیر (digitsPattern) به صورت
هم‌ارز وجودی بازنویسی می‌شود: X+ و X{m,n} در نگاه‌به‌عقب با
X و X{m} هم‌ارزند، چون آخرین تکرارها همان موقعیت را می‌سازند.
وابستگی تازه‌ای نیست.
"""
import re

import mr as _mr

_DELEGATE = object()


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    StructArray = H["StructArray"]
    multi_out = H["multi_out"]
    CAT = "متن و رشته"

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # ------------------------------------------------ pattern
    class PatternObject1326(StructArray):
        """MATLAB pattern value for the step-1326
        constructors (struct-backed, regex fragment plus
        description, mirroring ext_compat1217's shape so
        constructors here can wrap its patterns too)."""

        def __init__(self, regex, desc):
            super().__init__([], [[{}]])
            self.regex = regex
            self.desc = desc
            self._taraz_pattern1326 = True

    def is_pattern(v):
        return isinstance(v, PatternObject1326)

    def regex_of(name, v):
        """Regex fragment of a pattern operand: this
        module's pattern, an ext_compat1217 pattern (duck
        typed on .regex), or literal text."""
        if is_pattern(v):
            return v.regex
        if isinstance(v, StructArray) \
                and isinstance(getattr(v, "regex", None), str):
            return v.regex
        t = text_of(v)
        if t is not None:
            return re.escape(t)
        err(name, "ورودی باید pattern یا متن باشد")

    def bounds_of(name, a, lo_default):
        """(lo, hi) from [], [n] or [min, max]; hi None = Inf."""
        if not a:
            return lo_default, None
        vals = []
        for v in a:
            arr = np.asarray(v, dtype=float) \
                if type(v) is np.ndarray else None
            if arr is None or arr.size != 1:
                err(name, "کران باید عدد اسکالر باشد")
            x = float(arr.ravel()[0])
            if x == float("inf"):
                vals.append(None)
            elif x != int(x) or x < 0:
                err(name, "کران باید عدد صحیح نامنفی یا Inf باشد")
            else:
                vals.append(int(x))
        if len(vals) == 1:
            if vals[0] is None:
                err(name, "شمار دقیق Inf نمی‌شود")
            return vals[0], vals[0]
        lo, hi = vals
        if lo is None:
            err(name, "min نمی‌تواند Inf باشد")
        if hi is not None and hi < lo:
            err(name, "max از min کوچک‌تر است")
        return lo, hi

    def repeat(atom, lo, hi):
        if lo == 0 and hi is None:
            return f"(?:{atom})*"
        if lo == 1 and hi is None:
            return f"(?:{atom})+"
        if lo == 0 and hi == 1:
            return f"(?:{atom})?"
        if hi is None:
            return f"(?:{atom}){{{lo},}}"
        if lo == hi:
            if lo == 0:
                return "(?:)"
            return f"(?:{atom}){{{lo}}}"
        return f"(?:{atom}){{{lo},{hi}}}"

    # ------------------------------------------- constructors
    def character_list_pattern(it, a):
        name = "characterListPattern"
        if not a or len(a) > 3:
            err(name, f"{name}(characters)، {name}(characters,n) "
                      f"یا {name}(characters,min,max) است")
        t = text_of(a[0])
        if t is None or t == "":
            err(name, "characters متن ناتهی است")
        lo, hi = bounds_of(name, a[1:], 1)
        atom = "[" + "".join(
            "\\" + ch if ch in r"\]^-" else ch for ch in t) + "]"
        return PatternObject1326(
            repeat(atom, lo, hi), f"{name}({t!r})")

    def as_many_of_pattern(it, a):
        name = "asManyOfPattern"
        if not a or len(a) > 3:
            err(name, f"{name}(pat)، {name}(pat,n) یا "
                      f"{name}(pat,min,max) است")
        lo, hi = bounds_of(name, a[1:], 0)
        return PatternObject1326(
            repeat(regex_of(name, a[0]), lo, hi), f"{name}(...)")

    def optional_pattern(it, a):
        name = "optionalPattern"
        if len(a) != 1:
            err(name, f"{name}(pat) است")
        return PatternObject1326(
            repeat(regex_of(name, a[0]), 0, 1), f"{name}(...)")

    def look_ahead_boundary(it, a):
        name = "lookAheadBoundary"
        if len(a) != 1:
            err(name, f"{name}(pat) است")
        return PatternObject1326(
            f"(?={regex_of(name, a[0])})", f"{name}(...)")

    _TAIL_QUANT = re.compile(
        r"^(.*?)(\+|\*|\?|\{(\d+)(?:,(\d*))?\})$", re.DOTALL)

    def look_behind_boundary(it, a):
        name = "lookBehindBoundary"
        if len(a) != 1:
            err(name, f"{name}(pat) است")
        rx = regex_of(name, a[0])
        try:
            re.compile(f"(?<={rx})")
            return PatternObject1326(f"(?<={rx})", f"{name}(...)")
        except re.error:
            pass
        # Variable-width lookbehind: X+, X* and X? ending at a
        # position are existence-equivalent to X, empty and
        # empty; X{m,n} and X{m,} to X{m} (the last m
        # repetitions end at the same position).
        m = _TAIL_QUANT.match(rx)
        if m:
            base, quant = m.group(1), m.group(2)
            if quant == "+":
                fixed = base
            elif quant in ("*", "?"):
                fixed = "(?:)"
            else:
                lo = int(m.group(3))
                fixed = "(?:)" if lo == 0 else f"{base}{{{lo}}}"
            try:
                re.compile(f"(?<={fixed})")
                return PatternObject1326(
                    f"(?<={fixed})", f"{name}(...)")
            except re.error:
                pass
        err(name, "الگوی نگاه‌به‌عقب پهنای متغیر دارد و "
                  "بازنویسی هم‌ارزش نشد")

    def boundary_pattern(name, start_rx, end_rx):
        def fn(it, a):
            if not a:
                return PatternObject1326(
                    f"(?:{start_rx}|{end_rx})", name)
            if len(a) != 1:
                err(name, f"{name}، {name}('start') یا "
                          f"{name}('end') است")
            t = text_of(a[0])
            if t is not None and t.lower() == "start":
                return PatternObject1326(start_rx, f"{name}('start')")
            if t is not None and t.lower() == "end":
                return PatternObject1326(end_rx, f"{name}('end')")
            err(name, f"{name}('start') یا {name}('end') است")
        return fn

    def regexp_pattern(it, a):
        name = "regexpPattern"
        if len(a) != 1:
            err(name, f"{name}(expression) است")
        t = text_of(a[0])
        if t is None:
            err(name, "expression متن عبارت منظم است")
        try:
            re.compile(t)
        except re.error as e:
            err(name, f"عبارت منظم نامعتبر است: {e}")
        return PatternObject1326(t, f"{name}({t!r})")

    def case_pattern(name, flag):
        def fn(it, a):
            if len(a) != 1:
                err(name, f"{name}(pat) است")
            return PatternObject1326(
                f"(?{flag}:{regex_of(name, a[0])})",
                f"{name}(...)")
        return fn

    # ------------------------------------------------ textwrap
    def wrap_one(s, width):
        lines = []
        for para in s.split("\n"):
            words = para.split()
            if not words:
                lines.append("")
                continue
            cur = words[0]
            for w in words[1:]:
                if len(cur) + 1 + len(w) > width:
                    lines.append(cur)
                    cur = w
                else:
                    cur = cur + " " + w
            lines.append(cur)
        return lines

    def textwrap(it, a):
        name = "textwrap"
        if len(a) != 2:
            err(name, f"{name}(in,width) است")
        arr = np.asarray(a[1], dtype=float) \
            if type(a[1]) is np.ndarray else None
        if arr is None or arr.size != 1:
            err(name, "width عدد اسکالر است")
        width = float(arr.ravel()[0])
        if width != int(width) or width < 1:
            err(name, "width عدد صحیح مثبت است")
        width = int(width)
        v = a[0]
        # غلام: گام ۱۴۱۲ (X12) خروجی textwrap برای هر ورودی
        # (سلول‌رشته‌ای، آرایهٔ رشته‌ای، اسکالر رشته‌ای)
        # سلول‌رشته‌ای است و خروجی دوم بی‌کنترل رابط کاربری
        # بردار صفر [0 0 0 0] است؛ پیش‌تر ورودی رشته‌ای آرایهٔ
        # رشته‌ای برمی‌گشت و خروجی دوم نبود.
        if isinstance(v, StringArray):
            out = []
            for x in v.flat_column_major():
                if x is None:
                    err(name, "missing شکستنی نیست")
                out.extend(wrap_one(x, width))
            return multi_out(it, [CellArray([[line] for line in out]),
                                  np.zeros((1, 4))])
        if isinstance(v, CellArray):
            out = []
            for x in v.flat_column_major():
                t = text_of(x)
                if t is None:
                    err(name, "خانه‌های سلول باید متن باشند")
                out.extend(wrap_one(t, width))
            return multi_out(it, [CellArray([[line] for line in out]),
                                  np.zeros((1, 4))])
        err(name, "ورودی سلول‌رشته‌ای یا آرایهٔ رشته‌ای است")

    # --------------------------------------------- text grids
    def texts(a, name):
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

    # ------------------------- pattern text functions (patch)
    def pattern_text_fn(name, a):
        if len(a) < 2 or not is_pattern(a[1]):
            return _DELEGATE
        rx = re.compile(a[1].regex, re.DOTALL)
        grid, rebuild = texts(a[0], name)
        shape = shape_of(grid)
        if name in ("insertBefore", "insertAfter"):
            if len(a) != 3:
                return _DELEGATE
            news = text_grid_arg(a[2], name, "متن تازه", shape)
            out = []
            for i, row in enumerate(grid):
                orow = []
                for j, s in enumerate(row):
                    new = news[i][j]
                    if s is None or new is None:
                        orow.append(None)
                    elif name == "insertAfter":
                        orow.append(rx.sub(
                            lambda m: m.group() + new, s))
                    else:
                        orow.append(rx.sub(
                            lambda m: new + m.group(), s))
                out.append(orow)
            return rebuild(out)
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

    def intercept(name, a, requested):
        if requested > 1:
            return _DELEGATE
        if name == "class" and len(a) == 1 and is_pattern(a[0]):
            return "pattern"
        if name == "isa" and len(a) == 2 and is_pattern(a[0]):
            t = text_of(a[1])
            if t is None:
                return _DELEGATE
            return np.array([[t == "pattern"]], dtype=bool)
        if name == "isobject" and len(a) == 1 and is_pattern(a[0]):
            return np.array([[True]], dtype=bool)
        if name in ("contains", "count", "extract", "erase",
                    "replace", "split", "startsWith",
                    "endsWith", "matches", "insertBefore",
                    "insertAfter"):
            return pattern_text_fn(name, a)
        return _DELEGATE

    def install_patches():
        if getattr(_mr, "_fuzz1326_installed", False):
            return
        _mr._fuzz1326_installed = True
        Interp = _mr.Interpreter
        orig_call_named = Interp.call_named
        watched = ("class", "isa", "isobject", "contains",
                   "count", "extract", "erase", "replace",
                   "split", "startsWith", "endsWith", "matches",
                   "insertBefore", "insertAfter")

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

        # Bare textBoundary / lineBoundary are zero-argument
        # calls in MATLAB, like the bare pattern constructors
        # ext_compat1217 intercepts.
        orig_eval = Interp.eval
        bare = {
            "textBoundary": boundary_pattern(
                "textBoundary", r"\A", r"\Z"),
            "lineBoundary": boundary_pattern(
                "lineBoundary", r"(?m:^)", r"(?m:$)"),
        }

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

    def ctor_help(name, sig, what, example):
        return (f"pat = {sig}\n{what}؛ class آن 'pattern' است و "
                "در contains و extract و replace و insertBefore "
                "و مانندشان کار می‌کند.\n"
                f"مثال: {example}")

    return {
        "characterListPattern": (
            character_list_pattern,
            ctor_help(
                "characterListPattern",
                "characterListPattern(characters)",
                "الگوی یک یا چند نویسه از فهرست characters "
                "می‌سازد؛ با n دقیقاً n و با min,max میان آن دو",
                "extract('a1b2', characterListPattern('ab'))"),
            (-1, 1), CAT),
        "asManyOfPattern": (
            as_many_of_pattern,
            ctor_help(
                "asManyOfPattern", "asManyOfPattern(pat)",
                "الگوی صفر یا چند تکرار pat می‌سازد؛ با n "
                "دقیقاً n و با min,max میان آن دو",
                "extract('a123b', asManyOfPattern(digitsPattern,2,3))"),
            (-1, 1), CAT),
        "optionalPattern": (
            optional_pattern,
            ctor_help(
                "optionalPattern", "optionalPattern(pat)",
                "الگوی صفر یا یک رخداد pat می‌سازد",
                "matches('12', optionalPattern(digitsPattern))"),
            (1, 1), CAT),
        "lookAheadBoundary": (
            look_ahead_boundary,
            ctor_help(
                "lookAheadBoundary", "lookAheadBoundary(pat)",
                "مرز صفرپهنای پیش از pat می‌سازد",
                "contains('a1', lookAheadBoundary(digitsPattern))"),
            (1, 1), CAT),
        "lookBehindBoundary": (
            look_behind_boundary,
            ctor_help(
                "lookBehindBoundary", "lookBehindBoundary(pat)",
                "مرز صفرپهنای پس از pat می‌سازد",
                "contains('1a', lookBehindBoundary(digitsPattern))"),
            (1, 1), CAT),
        "textBoundary": (
            boundary_pattern("textBoundary", r"\A", r"\Z"),
            ctor_help(
                "textBoundary", "textBoundary('start')",
                "مرز آغاز یا پایان متن می‌سازد؛ بی‌ورودی هر دو",
                "contains('abc', textBoundary('start'))"),
            (-1, 1), CAT),
        "lineBoundary": (
            boundary_pattern(
                "lineBoundary", r"(?m:^)", r"(?m:$)"),
            ctor_help(
                "lineBoundary", "lineBoundary('start')",
                "مرز آغاز یا پایان خط می‌سازد؛ بی‌ورودی هر دو",
                "contains('abc', lineBoundary)"),
            (-1, 1), CAT),
        "regexpPattern": (
            regexp_pattern,
            ctor_help(
                "regexpPattern", "regexpPattern(expression)",
                "از عبارت منظم expression الگو می‌سازد",
                r"extract('a12b3', regexpPattern('\d+'))"),
            (1, 1), CAT),
        "caseSensitivePattern": (
            case_pattern("caseSensitivePattern", "-i"),
            ctor_help(
                "caseSensitivePattern",
                "caseSensitivePattern(pat)",
                "pat را حساس به بزرگی حروف می‌کند",
                "matches('Ab', caseSensitivePattern(lettersPattern))"),
            (1, 1), CAT),
        "caseInsensitivePattern": (
            case_pattern("caseInsensitivePattern", "i"),
            ctor_help(
                "caseInsensitivePattern",
                "caseInsensitivePattern(pat)",
                "pat را بی‌حساسیت به بزرگی حروف می‌کند",
                "matches('AB', caseInsensitivePattern(lettersPattern))"),
            (1, 1), CAT),
        "textwrap": (
            textwrap,
            "out = textwrap(in, width)  یا  [out, position] = "
            "textwrap(in, width)\n"
            "متن‌های سلول‌رشته‌ای یا آرایهٔ رشته‌ای in را به "
            "خط‌هایی با پهنای حداکثر width می‌شکند و "
            "سلول‌رشته‌ای برمی‌گرداند.\n"
            "مثال: out = textwrap({'hello world foo'}, 5)",
            (2, 2), CAT),
    }
