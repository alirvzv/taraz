"""Plan-2 step 217 (Lane 1): compose / matches / extract /
eraseBetween / replaceBetween / isStringScalar /
convertCharsToStrings / convertStringsToChars /
convertContainedStringsToChars -- all nine were undefined
in Taraz (retime/synchronize already exist, so the string
family was the genuine gap).

Documented semantics followed (MathWorks pages read
2026-12-24):
- compose(formatSpec,A...): output rows follow the data
  rows, values are consumed in column order, the format
  repeats as extra output columns when values exceed the
  operators, and leftover operators stay unchanged when
  values run out.  A string formatSpec returns a string
  array, a char formatSpec a cell array.  compose(txt)
  translates escape sequences and leaves formatting
  operators (and \\\\) in place.  '%s'/'%d' of a
  non-integer number overrides to %e, as documented;
  '%s' of an integer code gives the character.  The
  %*d star width/precision form and cell/datetime data
  reject by name instead of approximating; a char data
  argument is one text value.
- matches(str,pat[,'IgnoreCase',true]): the whole string
  must match; a pat array matches if any element matches.
  Categorical input matches against category names.
- extract(str,pat): every non-overlapping occurrence of
  the literal pattern(s), in text order; a scalar yields
  a column, an array yields one row per element and one
  column per match and every element must contain the
  same number of matches (else a named error, as with
  split).  extract(str,pos) is the character at the
  1-based position.  Char/cell input yields a cell array,
  string input a string array; no match in a scalar is a
  0x0 empty array of that kind.
- eraseBetween / replaceBetween: text boundaries are
  exclusive by default, numeric positions inclusive;
  'Boundaries','inclusive'/'exclusive' forces either.
  Every non-overlapping boundary pair in an element is
  erased/replaced; a missing boundary leaves the element
  unchanged.  Start/end/newText are scalar or the same
  size as str.  Mixed text/numeric boundaries reject.
- isStringScalar: true only for a 1x1 string array.
- convertCharsToStrings: char -> string scalar, cell
  array of character vectors -> string array of the same
  size, anything else unaltered; several arguments at
  once.  (Taraz has no multi-row char matrix, so that
  documented case cannot arise.)
- convertStringsToChars: string scalar -> character
  vector, other string array -> cell array of character
  vectors of the same size, empty/missing -> '',
  anything else unaltered.
- convertContainedStringsToChars: the same conversion
  recursively at any level of a cell array or structure;
  tables and other types stay unaltered, as documented.
Pattern objects do not exist in Taraz yet; every pattern
argument here is literal text, and non-text pattern
arguments reject by name.

Witness: test_compat217.py -- 14 of 17 guard tests red
before (all undefined-function errors; the three
error-assertion tests passed vacuously), green after;
reference values are the documented MathWorks examples
named in the test docstring.
"""
import re
import struct as _struct


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    StructArray = H["StructArray"]
    CategoricalArray = H["CategoricalArray"]
    CAT = "متن و رشته"

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # ---------- text grids ----------
    def text_grid(v, name, categorical=False):
        """(kind, grid, shape); grid rows of str / None
        (missing).  kind: char|string|cell|categorical."""
        if isinstance(v, str):
            return "char", [[v]], (1, 1)
        if isinstance(v, StringArray):
            return ("string", [list(r) for r in v.data],
                    v.shape)
        if categorical and isinstance(v, CategoricalArray):
            return ("categorical",
                    [list(r) for r in v.data], v.shape)
        if isinstance(v, CellArray):
            grid = []
            for row in v.data:
                out = []
                for c in row:
                    t = text_of(c)
                    if t is None:
                        err(name, "سلول‌ها باید بردار "
                                  "نویسه‌ای یا رشتهٔ اسکالر "
                                  "باشند")
                    out.append(t)
                grid.append(out)
            return "cell", grid, v.shape
        err(name, "ورودی باید رشته، بردار نویسه‌ای یا سلول "
                  "رشته‌ای باشد؛ شیء pattern در تراز هنوز "
                  "نیست و الگو متن لفظی است")

    def rebuild(kind, grid, shape=None):
        if kind == "char":
            return grid[0][0]
        ncols = shape[1] if shape and not grid else None
        if kind == "string":
            return StringArray(grid, ncols=ncols)
        return CellArray(grid, ncols=ncols)

    def broadcast_text(v, shape, name, what):
        kind, grid, vshape = text_grid(v, name)
        if vshape == (1, 1):
            return [[grid[0][0]] * shape[1]
                    for _ in range(shape[0])]
        if vshape == shape:
            return grid
        err(name, f"{what} اسکالر یا هم‌اندازهٔ str است "
                  f"({shape[0]}x{shape[1]})")

    def broadcast_pos(v, shape, name, what):
        a = np.asarray(v)
        if a.dtype == bool or not np.issubdtype(
                a.dtype, np.number):
            err(name, f"{what} عددی است")
        a = np.asarray(a, dtype=float)
        if a.size == 1:
            return [[float(a.ravel()[0])] * shape[1]
                    for _ in range(shape[0])]
        if a.shape == shape:
            return a.tolist()
        err(name, f"{what} اسکالر یا هم‌اندازهٔ str است "
                  f"({shape[0]}x{shape[1]})")

    def pat_list(v, name):
        kind, grid, shape = text_grid(v, name)
        return [grid[i][j] for j in range(shape[1])
                for i in range(shape[0])]

    def logical_grid(rows):
        if not rows:
            return np.empty((0, 0), dtype=bool)
        return np.asarray(rows, dtype=bool)

    # ---------- matches ----------
    def matches(it, args):
        if len(args) not in (2, 4):
            err("matches", "TF = matches(str, pat) یا "
                           "matches(str, pat, "
                           "'IgnoreCase', true)")
        ignore = False
        if len(args) == 4:
            opts = H["name_value"]("matches", list(args[2:]),
                                   ["IgnoreCase"])
            v = np.asarray(opts["IgnoreCase"])
            if v.size != 1:
                err("matches", "'IgnoreCase' منطقی اسکالر "
                               "است")
            ignore = bool(v.ravel()[0])
        kind, grid, shape = text_grid(args[0], "matches",
                                      categorical=True)
        pats = [p for p in pat_list(args[1], "matches")
                if p is not None]
        if ignore:
            pats = [p.casefold() for p in pats]
        rows = []
        for row in grid:
            out = []
            for s in row:
                if s is None:
                    out.append(False)
                else:
                    t = s.casefold() if ignore else s
                    out.append(t in pats)
            rows.append(out)
        if shape[0] == 0:
            return np.empty(shape, dtype=bool)
        return logical_grid(rows)

    # ---------- extract ----------
    def occurrences(s, pats):
        found, pos = [], 0
        while pos <= len(s):
            best = None
            for p in pats:
                i = s.find(p, pos)
                if i >= 0 and (best is None or i < best[0]
                               or (i == best[0] and len(p)
                                   > len(best[1]))):
                    best = (i, p)
            if best is None:
                break
            found.append(s[best[0]:best[0] + len(best[1])])
            pos = best[0] + len(best[1])
        return found

    def extract(it, args):
        if len(args) != 2:
            err("extract", "newStr = extract(str, pat) یا "
                           "extract(str, pos)")
        kind, grid, shape = text_grid(args[0], "extract")
        out_kind = "string" if kind == "string" else "cell"
        if isinstance(args[1], np.ndarray):
            pos = broadcast_pos(args[1], shape, "extract",
                                "pos")
            rows = []
            for i, row in enumerate(grid):
                out = []
                for j, s in enumerate(row):
                    if s is None:
                        out.append(None)
                        continue
                    p = pos[i][j]
                    if p != int(p) or not 1 <= p <= len(s):
                        err("extract", "pos جایگاه ۱-مبنای "
                                       "درون رشته است")
                    out.append(s[int(p) - 1])
                rows.append(out)
            return rebuild(out_kind, rows, shape)
        pats = pat_list(args[1], "extract")
        if not pats or any(p is None or p == ""
                           for p in pats):
            err("extract", "pat متن ناتهی است؛ شیء "
                           "pattern در تراز هنوز نیست")
        elems = [grid[i][j] for j in range(shape[1])
                 for i in range(shape[0])]
        per = [None if s is None else occurrences(s, pats)
               for s in elems]
        if shape == (1, 1):
            if per[0] is None:
                return rebuild(out_kind, [[None]])
            if not per[0]:
                return rebuild(out_kind, [], (0, 0))
            return rebuild(out_kind, [[m] for m in per[0]])
        counts = [len(m) for m in per if m is not None]
        if counts and len(set(counts)) > 1:
            err("extract", "همهٔ عنصرها باید شمار برابری "
                           f"تطابق داشته باشند ({counts})")
        k = counts[0] if counts else 1
        rows = [m if m is not None else [None] * k
                for m in per]
        return rebuild(out_kind, rows, (len(rows), k))

    # ---------- eraseBetween / replaceBetween ----------
    def between(name, args, has_new):
        need = 4 if has_new else 3
        if len(args) not in (need, need + 2):
            form = (f"newStr = {name}(str, start, end"
                    + (", newText)" if has_new else ")"))
            err(name, form + " با گزینهٔ اختیاری "
                             "'Boundaries'")
        bounds = None
        if len(args) == need + 2:
            opts = H["name_value"](name, list(args[need:]),
                                   ["Boundaries"])
            b = opts["Boundaries"]
            if not isinstance(b, str) or b.strip().lower() \
                    not in ("inclusive", "exclusive"):
                err(name, "'Boundaries' یکی از 'inclusive' "
                          "و 'exclusive' است")
            bounds = b.strip().lower()
        kind, grid, shape = text_grid(args[0], name)
        start_v, end_v = args[1], args[2]
        numeric = [isinstance(v, np.ndarray)
                   for v in (start_v, end_v)]
        if numeric[0] != numeric[1]:
            err(name, "مرز آغاز و پایان هر دو متن یا هر دو "
                      "جایگاه عددی‌اند، نه آمیخته")
        if bounds is None:
            bounds = "inclusive" if numeric[0] else "exclusive"
        if numeric[0]:
            starts = broadcast_pos(start_v, shape, name,
                                   "startPos")
            ends = broadcast_pos(end_v, shape, name,
                                 "endPos")
        else:
            starts = broadcast_text(start_v, shape, name,
                                    "startPat")
            ends = broadcast_text(end_v, shape, name,
                                  "endPat")
        if has_new:
            news = broadcast_text(args[3], shape, name,
                                  "newText")
        else:
            news = [[""] * shape[1] for _ in range(shape[0])]
        rows = []
        for i, row in enumerate(grid):
            out = []
            for j, s in enumerate(row):
                if s is None:
                    out.append(None)
                    continue
                new = news[i][j]
                if numeric[0]:
                    out.append(_between_pos(
                        name, s, starts[i][j], ends[i][j],
                        new, bounds, kind))
                else:
                    out.append(_between_text(
                        name, s, starts[i][j], ends[i][j],
                        new, bounds, kind))
            rows.append(out)
        return rebuild(kind, rows, shape)

    def _between_pos(name, s, start, end, new, bounds,
                     kind):
        if start != int(start) or end != int(end) \
                or not 1 <= start <= end <= len(s):
            err(name, "جایگاه‌ها عدد صحیح‌اند و "
                      "1 <= startPos <= endPos <= "
                      "strlength(str)")
        if new is None:
            if kind != "string":
                err(name, "newText گمشده فقط با str رشته‌ای "
                          "می‌آید")
            return None
        start, end = int(start), int(end)
        if bounds == "inclusive":
            return s[:start - 1] + new + s[end:]
        if end > start:
            return s[:start] + new + s[end - 1:]
        return s[:start] + new + s[start:]

    def _between_text(name, s, sp, ep, new, bounds, kind):
        if sp is None or ep is None:
            return None if kind == "string" else s
        if sp == "" or ep == "":
            err(name, "مرزهای متنی ناتهی‌اند")
        parts, pos, hit = [], 0, False
        while True:
            i = s.find(sp, pos)
            if i < 0:
                break
            j = s.find(ep, i + len(sp))
            if j < 0:
                break
            hit = True
            if new is None:
                if kind != "string":
                    err(name, "newText گمشده فقط با str "
                              "رشته‌ای می‌آید")
                return None
            if bounds == "inclusive":
                parts.append(s[pos:i])
                parts.append(new)
            else:
                parts.append(s[pos:i + len(sp)])
                parts.append(new)
                parts.append(ep)
            pos = j + len(ep)
        if not hit:
            return s
        parts.append(s[pos:])
        return "".join(parts)

    def erase_between(it, args):
        return between("eraseBetween", args, False)

    def replace_between(it, args):
        return between("replaceBetween", args, True)

    # ---------- compose ----------
    _ESC = {"a": "\a", "b": "\b", "f": "\f", "n": "\n",
            "r": "\r", "t": "\t", "v": "\v"}
    _OP_RE = re.compile(
        r"%([-+ 0#]*)(\d+)?(?:\.(\d*))?([bt])?"
        r"([diouxXeEfFgGcs])")

    def _has_operator(fmt):
        return _OP_RE.search(fmt.replace("%%", "")) \
            is not None

    def _tokenize(fmt, mode):
        """mode 'data': escapes and %% translate, operators
        are tokens.  mode 'text': compose(txt) -- escapes
        translate, operators stay literal; with operators
        present \\\\ and %% also stay literal."""
        has_op = _has_operator(fmt)
        tokens, lit, i = [], [], 0

        def flush():
            if lit:
                tokens.append(("lit", "".join(lit)))
                lit.clear()

        while i < len(fmt):
            ch = fmt[i]
            if ch == "\\" and i + 1 < len(fmt):
                nxt = fmt[i + 1]
                if nxt == "\\":
                    lit.append("\\\\" if mode == "text"
                               and has_op else "\\")
                    i += 2
                elif nxt in _ESC:
                    lit.append(_ESC[nxt])
                    i += 2
                elif nxt == "x":
                    m = re.match(r"[0-9a-fA-F]{1,4}",
                                 fmt[i + 2:])
                    if m:
                        lit.append(chr(int(m.group(), 16)))
                        i += 2 + len(m.group())
                    else:
                        lit.append("\\x")
                        i += 2
                elif nxt in "01234567":
                    m = re.match(r"[0-7]{1,3}", fmt[i + 1:])
                    lit.append(chr(int(m.group(), 8)))
                    i += 1 + len(m.group())
                else:
                    lit.append("\\" + nxt)
                    i += 2
            elif ch == "%" and fmt[i + 1:i + 2] == "%":
                lit.append("%%" if mode == "text" else "%")
                i += 2
            elif ch == "%":
                m = _OP_RE.match(fmt, i)
                if m is None:
                    if mode == "data":
                        err("compose", "عملگر قالب‌بندی "
                                       f"نامعتبر نزدیک "
                                       f"{fmt[i:i + 8]!r}")
                    lit.append(ch)
                    i += 1
                elif mode == "text":
                    lit.append(m.group())
                    i = m.end()
                else:
                    flush()
                    tokens.append(("op", m))
                    i = m.end()
            else:
                lit.append(ch)
                i += 1
        flush()
        return tokens

    def _pad(core, flags, width, zero=False):
        if width is None or len(core) >= width:
            return core
        fill = width - len(core)
        if "-" in flags:
            return core + " " * fill
        if zero and "0" in flags:
            sign = ""
            rest = core
            if rest[:1] in "+- ":
                sign, rest = rest[0], rest[1:]
            elif rest[:2].lower() == "0x":
                sign, rest = rest[:2], rest[2:]
            return sign + "0" * fill + rest
        return " " * fill + core

    class _CharText(str):
        # غلام: متن نویسه‌ای (char) از عنصر رشته‌ای جداست تا
        # تبدیل عددی فقط روی char کد نویسه را بخواند (گام ۱۴۱۹)
        pass

    def _format_value(m, value):
        flags, width, prec, subtype, conv = m.groups()
        width = int(width) if width else None
        prec = int(prec) if prec not in (None, "") \
            else (0 if prec == "" else None)
        if value is None:
            err("compose", "دادهٔ گمشده (missing) در compose "
                           "پشتیبانی نمی‌شود")
        if isinstance(value, str):
            if conv == "s":
                core = value if prec is None \
                    else value[:prec]
                return _pad(core, flags, width)
            if conv == "c":
                core = value[:1]
                return _pad(core, flags, width)
            if isinstance(value, _CharText) and value:
                # غلام: تبدیل عددی روی char کد نویسه است؛
                # مصرف نویسه‌به‌نویسه در compose انجام می‌شود
                value = ord(value[0])
            else:
                err("compose", f"تبدیل %{conv} عدد می‌خواهد، "
                               "متن آمد")
        # غلام: عدد صحیح بومی (int64/uint64) دقیق می‌ماند و از
        # double رد نمی‌شود تا بالای flintmax گرد نشود (۱۴۱۹)
        exact = None
        if isinstance(value, np.integer) or (
                isinstance(value, int)
                and not isinstance(value, bool)):
            exact = int(value)
        v = float(np.real(value)) \
            if isinstance(value, complex) else float(value)
        if subtype:
            if conv not in "xXou":
                err("compose", f"زیرنوع %{subtype}{conv} "
                               "پشتیبانی نمی‌شود")
            if subtype == "b":
                bits = _struct.unpack(
                    ">Q", _struct.pack(">d", v))[0]
                digits = 16
            else:
                bits = _struct.unpack(
                    ">I", _struct.pack(">f", v))[0]
                digits = 8
            if conv == "u":
                core = str(bits)
            elif conv == "o":
                core = format(bits, "o")
            else:
                core = format(bits, "0%d%s" % (digits, conv))
            return _pad(core, flags, width, zero=True)
        # غلام: NaN و Inf پیش از هر تبدیل عدد صحیح چاپ می‌شوند،
        # نه خطای خام پایتون (گام ۱۴۱۹، X13)
        if np.isnan(v) or np.isinf(v):
            core = "NaN" if np.isnan(v) else \
                ("-Inf" if v < 0 else "Inf")
            if core == "Inf" and "+" in flags:
                core = "+Inf"
            elif core == "Inf" and " " in flags:
                core = " Inf"
            return _pad(core, flags, width)
        if conv in "sc":
            if v == int(v) and 0 <= v <= 0x10FFFF \
                    and not (0xD800 <= v <= 0xDFFF):
                core = chr(int(v))
                if conv == "s" and prec is not None:
                    core = core[:prec]
                return _pad(core, flags, width)
            if conv == "c":
                err("compose", "%c کد نویسهٔ معتبر می‌خواهد")
            conv = "e"          # documented %s override
            if prec is None:
                prec = 6
        if conv in "diouxX" and exact is None \
                and v != int(v):
            conv = "e"          # documented %d override
            if prec is None:
                prec = 6
        spec = "%" + flags.replace("#", "") \
            + ("" if width is None else str(width)) \
            + ("" if prec is None else "." + str(prec))
        if conv in "diu":
            # غلام: مقدار دقیق صحیح، بی‌گردشدن double (۱۴۱۹)
            iv = exact if exact is not None else int(v)
            if conv == "u" and iv < 0 and exact is not None:
                bits = getattr(value, "dtype", None)
                iv %= 1 << (bits.itemsize * 8
                            if bits is not None else 64)
            return (spec + "d") % iv
        if conv in "oxX":
            if exact is not None:
                # غلام: پیچش منفی به پهنای نوع بومی است (۱۴۱۹)
                bits = getattr(value, "dtype", None)
                iv = exact % (1 << (bits.itemsize * 8
                                    if bits is not None
                                    else 64))
            else:
                iv = int(v) % (1 << 32) if v < 0 else int(v)
            core = (spec + conv) % iv
            if "#" in flags and conv == "o" and iv != 0:
                core = core.replace(
                    format(iv, "o"), "0" + format(iv, "o"),
                    1) if "0" not in flags else core
                if "0" in flags and width \
                        and len(core) < width:
                    core = _pad(core, flags, width,
                                zero=True)
            if "#" in flags and conv in "xX" and iv != 0:
                prefix = "0x" if conv == "x" else "0X"
                body = format(iv, conv)
                if prec is not None:
                    body = body.rjust(prec, "0")
                core = _pad(prefix + body, flags, width,
                            zero=True)
            return core
        return (spec + conv) % v

    def _page_indices(trailing):
        # غلام: شاخص صفحه‌ها به ترتیب ستون‌محور متلب (۱۴۱۹)
        import itertools as _it
        if not trailing:
            return [()]
        return [tuple(reversed(t)) for t in _it.product(
            *[range(d) for d in reversed(trailing)])]

    def _data_rows(v):
        """(rows, cols, pages, trailing) for one data arg;
        pages are row grids, one per trailing-dimension
        page in column-major order (step 1419)."""
        CharArray = H.get("CharArray")
        if CharArray is not None and isinstance(v, CharArray):
            # غلام: ماتریس نویسه‌ای سطر‌به‌سطر خوانده می‌شود،
            # نه فقط سطر نخست (گام ۱۴۱۹، X13)
            return (len(v.rows), 1,
                    [[[_CharText(row)] for row in v.rows]],
                    ())
        if isinstance(v, str):
            return 1, 1, [[[_CharText(v)]]], ()
        if isinstance(v, StringArray):
            if v._nd_shape is not None:
                # غلام: دادهٔ رشته‌ای چندبعدی صفحه‌به‌صفحه
                # پذیرفته می‌شود (گام ۱۴۱۹، X13)
                r, c = v._nd_shape[0], v._nd_shape[1]
                trailing = tuple(v._nd_shape[2:])
                pages = []
                for p in range(len(_page_indices(trailing))):
                    base = p * r * c
                    pages.append(
                        [[v._nd_flat[base + i + j * r]
                          for j in range(c)]
                         for i in range(r)])
                return r, c, pages, trailing
            r, c = v.shape
            return r, c, [[list(row) for row in v.data]], ()
        if isinstance(v, np.ndarray):
            if v.ndim > 2:
                # غلام: دادهٔ عددی چندبعدی مستند است و
                # صفحه‌به‌صفحه قالب می‌خورد (گام ۱۴۱۹، X13)
                r, c = v.shape[0], v.shape[1]
                trailing = tuple(v.shape[2:])
                pages = []
                for idx in _page_indices(trailing):
                    a = v[(slice(None), slice(None)) + idx]
                    pages.append(
                        [[a[i, j] for j in range(c)]
                         for i in range(r)])
                return r, c, pages, trailing
            a = v.reshape(v.shape if v.ndim == 2
                          else (1, v.size))
            grid = [[a[i, j] for j in range(a.shape[1])]
                    for i in range(a.shape[0])]
            return a.shape[0], a.shape[1], [grid], ()
        err("compose", "داده عددی، منطقی، بردار نویسه‌ای "
                       "یا رشته‌ای است؛ سلول و datetime "
                       "پشتیبانی نمی‌شود")

    def compose(it, args):
        if not args:
            err("compose", "str = compose(formatSpec, A) یا "
                           "compose(txt)")
        if len(args) == 1:
            kind, grid, shape = text_grid(args[0],
                                          "compose")
            rows = [[None if s is None else "".join(
                        t[1] for t in _tokenize(s, "text"))
                     for s in row] for row in grid]
            out_kind = "string" if kind == "string" \
                else "cell"
            return rebuild(out_kind, rows, shape)
        fmt_v = args[0]
        if isinstance(fmt_v, StringArray) \
                and fmt_v.size == 1:
            fmt, out_kind = fmt_v.data[0][0], "string"
        elif isinstance(fmt_v, str):
            fmt, out_kind = fmt_v, "cell"
        else:
            err("compose", "formatSpec رشتهٔ اسکالر یا "
                           "بردار نویسه‌ای است")
        if fmt is None:
            err("compose", "formatSpec گمشده نمی‌شود")
        if "%*" in fmt or ".*" in fmt:
            err("compose", "پهنای ستاره‌ای %*d پشتیبانی "
                           "نمی‌شود")
        tokens = _tokenize(fmt, "data")
        ops = [t for t in tokens if t[0] == "op"]
        if not ops:
            err("compose", "formatSpec با داده دست‌کم یک "
                           "عملگر قالب‌بندی می‌خواهد")
        datas = [_data_rows(v) for v in args[1:]]
        rows_n = max(r for r, c, g, t in datas)
        for r, c, g, t in datas:
            if r not in (0, 1, rows_n):
                err("compose", "همهٔ آرایه‌های داده شمار "
                               "سطر برابر یا یک سطر "
                               "می‌خواهند")
        # غلام: ابعاد دنباله‌ای چندبعدی میان آرگومان‌ها باید
        # یکی باشد یا تک‌صفحه‌ای پخش شود (گام ۱۴۱۹، X13)
        trailing = ()
        for r, c, g, t in datas:
            if t and t != trailing:
                if trailing and any(d != 1 for d in trailing) \
                        and any(d != 1 for d in t):
                    err("compose", "ابعاد چندبعدی آرایه‌های "
                                   "داده باید برابر باشند")
                if any(d != 1 for d in t) or not trailing:
                    trailing = t
        npages = len(_page_indices(trailing))
        total_cols = sum(c for r, c, g, t in datas)
        k = len(ops)
        # غلام: صفرستونی هم‌اندازهٔ ورودی برمی‌گردد و هیچ
        # عملگری اعمال نمی‌شود (گام ۱۴۱۹، X13)
        out_cols = 0 if total_cols == 0 \
            else -(-total_cols // k)
        pages = []
        for p in range(npages):
            rows = []
            for r in range(rows_n):
                values = []
                for dr, dc, grids, t in datas:
                    if dr == 0:
                        continue
                    grid = grids[p] if len(grids) > 1 \
                        else grids[0]
                    values.extend(grid[min(r, dr - 1)])
                row = []
                for q in range(out_cols):
                    # غلام: صف مقدارها؛ متن char زیر تبدیل
                    # عددی نویسه‌به‌نویسه مصرف می‌شود تا
                    # '%d-%d' روی 'ab' شود 97-98 (۱۴۱۹)
                    queue = list(values[q * k:(q + 1) * k])
                    parts = []
                    for t in tokens:
                        if t[0] == "lit":
                            parts.append(t[1])
                        elif queue:
                            val = queue.pop(0)
                            conv = t[1].groups()[4]
                            if isinstance(val, _CharText) \
                                    and conv not in "sc" \
                                    and len(val) > 1:
                                queue.insert(
                                    0, _CharText(val[1:]))
                                val = _CharText(val[:1])
                            parts.append(_format_value(
                                t[1], val))
                        else:
                            parts.append(t[1].group())
                    row.append("".join(parts))
                rows.append(row)
            pages.append(rows)
        shape = [rows_n, out_cols] + list(trailing)
        while len(shape) > 2 and shape[-1] == 1:
            shape.pop()
        if len(shape) == 2:
            return rebuild(out_kind, pages[0],
                           (rows_n, out_cols))
        # غلام: خروجی چندبعدی سطری‌به‌ازای هر صفحه است؛ شکل
        # دقیق در سند نیامده و این فرض صریح ثبت شده (۱۴۱۹)
        flat = [pages[p][i][j]
                for p in range(npages)
                for j in range(out_cols)
                for i in range(rows_n)]
        if out_kind == "string":
            return StringArray(pages[0])._as_nd(
                tuple(shape), flat)
        return CellArray(pages[0], nd_shape=tuple(shape),
                         nd_flat=flat)

    # ---------- isStringScalar / conversions ----------
    def is_string_scalar(it, args):
        if len(args) != 1:
            err("isStringScalar", "TF = isStringScalar(A)")
        v = args[0]
        return H["logical_scalar"](
            isinstance(v, StringArray) and v.size == 1)

    def _chars_to_strings(v):
        CharArray = H.get("CharArray")
        if CharArray is not None and isinstance(v, CharArray):
            # Step 1341 (fuzz1338 N01): one string per row of a
            # char matrix, trailing blank padding trimmed.
            return StringArray([[row.rstrip()]
                                for row in v.rows])
        if isinstance(v, str):
            return StringArray([[v]])
        if isinstance(v, CellArray) and all(
                isinstance(c, str)
                for c in v.flat_column_major()):
            return StringArray(
                [list(row) for row in v.data],
                ncols=v.shape[1] if not v.data else None)
        return v

    def _strings_to_chars(v):
        if isinstance(v, StringArray):
            if v.size == 1:
                s = v.data[0][0]
                return "" if s is None else s
            if v.size == 0:
                return CellArray([], ncols=v.shape[1])
            return CellArray(
                [["" if s is None else s for s in row]
                 for row in v.data])
        return v

    def _contained_to_chars(v):
        if isinstance(v, StringArray):
            return _strings_to_chars(v)
        if isinstance(v, CellArray):
            if v._nd_shape is not None:
                flat = [_contained_to_chars(c)
                        for c in v._nd_flat]
                r, c = v._nd_shape[0], v._nd_shape[1]
                page = [[flat[i + j * r] for j in range(c)]
                        for i in range(r)]
                return CellArray(page, nd_shape=v._nd_shape,
                                 nd_flat=flat)
            return CellArray(
                [[_contained_to_chars(c) for c in row]
                 for row in v.data],
                ncols=v.shape[1] if not v.data else None)
        if isinstance(v, StructArray):
            return StructArray(v.fields, [
                [{f: _contained_to_chars(d[f])
                  for f in v.fields} for d in row]
                for row in v.data])
        return v

    def _convert(name, fn):
        def run(it, args):
            if not args:
                err(name, f"B = {name}(A) یا "
                          f"[B1,...,Bn] = {name}(A1,...,An)")
            return multi_out(it, [fn(v) for v in args])
        return run

    return {
        "compose": (
            compose,
            "str = compose(formatSpec, A)  یا  str = "
            "compose(\"%d.^2 = %d\", X, Y)  یا  "
            "compose(txt)\nداده را سطربه‌سطر با عملگرهای "
            "formatSpec قالب می‌زند؛ مقدار بیشتر از عملگر "
            "قالب را در ستون تازه تکرار می‌کند و عملگر "
            "بی‌مقدار دست‌نخورده می‌ماند. formatSpec رشته‌ای "
            "آرایهٔ رشته‌ای و نویسه‌ای سلول می‌دهد. "
            "compose(txt) توالی‌های گریز (\\t و \\n) را "
            "ترجمه می‌کند و عملگرها را نگه می‌دارد. پهنای "
            "ستاره‌ای %*d پشتیبانی نمی‌شود.\nمثال: str = "
            "compose(\"%.8f\", pi)",
            (-1, 1), CAT),
        "matches": (
            matches,
            "TF = matches(str, pat)  یا  TF = matches(str, "
            "pat, 'IgnoreCase', true)\nدرست است اگر همهٔ "
            "str با pat برابر باشد (نه زیررشته)؛ اگر pat "
            "آرایه باشد، برابری با هر عنصرش کافی است.\n"
            "مثال: TF = matches([\"Mercury\",\"Earth\"], "
            "\"Earth\")",
            (-1, 1), CAT),
        "extract": (
            extract,
            "newStr = extract(str, pat)  یا  newStr = "
            "extract(str, pos)\nهمهٔ رخدادهای ناهم‌پوشان "
            "pat لفظی را به ترتیب متن برمی‌دارد؛ اسکالر "
            "ستونی می‌دهد و آرایه برای هر عنصر یک سطر و "
            "برای هر تطابق یک ستون (شمار تطابق همهٔ "
            "عنصرها باید برابر باشد). pos نویسهٔ جایگاه "
            "۱-مبنا را می‌دهد. ورودی نویسه‌ای/سلولی سلول "
            "و رشته‌ای رشته می‌دهد؛ شیء pattern هنوز "
            "نیست.\nمثال: newStr = extract(\"banana\", "
            "\"a\")",
            (2, 1), CAT),
        "eraseBetween": (
            erase_between,
            "newStr = eraseBetween(str, start, end)  یا  "
            "eraseBetween(str, 6, 12, 'Boundaries', "
            "'exclusive')\nمتن میان مرزها را پاک می‌کند؛ "
            "مرز متنی پیش‌فرض می‌ماند و مرز جایگاهی "
            "پیش‌فرض پاک می‌شود و 'Boundaries' هر دو را "
            "وارونه می‌کند. هر جفت مرز ناهم‌پوشان پاک "
            "می‌شود و مرز یافت‌نشده متن را دست‌نخورده "
            "می‌گذارد.\nمثال: newStr = eraseBetween("
            "\"Hello, world!\", \"Hello\", \"world\")",
            (-1, 1), CAT),
        "replaceBetween": (
            replace_between,
            "newStr = replaceBetween(str, start, end, "
            "newText)  یا  replaceBetween(str, 7, 11, "
            "'A.')\nمتن میان مرزها را با newText جایگزین "
            "می‌کند؛ مرز متنی پیش‌فرض می‌ماند و مرز "
            "جایگاهی پیش‌فرض جایگزین می‌شود و "
            "'Boundaries','inclusive'/'exclusive' هر دو "
            "را تحمیل می‌کند. start و end و newText "
            "اسکالر یا هم‌اندازهٔ str اند.\nمثال: newStr "
            "= replaceBetween(\"The quick brown fox\", "
            "\"quick \", \" fox\", \"red\")",
            (-1, 1), CAT),
        "isStringScalar": (
            is_string_scalar,
            "TF = isStringScalar(A)\nدرست است فقط اگر A "
            "آرایهٔ رشته‌ای 1x1 باشد (رشتهٔ گمشدهٔ اسکالر "
            "هم شمرده می‌شود).\nمثال: TF = "
            "isStringScalar(\"x\")",
            (1, 1), CAT),
        "convertCharsToStrings": (
            _convert("convertCharsToStrings",
                     _chars_to_strings),
            "B = convertCharsToStrings(A)  یا  [B1,B2] = "
            "convertCharsToStrings(A1, A2)\nبردار نویسه‌ای "
            "را رشتهٔ اسکالر و سلول بردارهای نویسه‌ای را "
            "آرایهٔ رشته‌ای هم‌اندازه می‌کند؛ هر نوع دیگر "
            "دست‌نخورده برمی‌گردد.\nمثال: B = "
            "convertCharsToStrings('hello')",
            (-1, -1), CAT),
        "convertStringsToChars": (
            _convert("convertStringsToChars",
                     _strings_to_chars),
            "B = convertStringsToChars(A)  یا  [B1,B2] = "
            "convertStringsToChars(A1, A2)\nرشتهٔ اسکالر را "
            "بردار نویسه‌ای و آرایهٔ رشته‌ای دیگر را سلول "
            "بردارهای نویسه‌ای هم‌اندازه می‌کند؛ عنصر تهی "
            "و گمشده '' می‌شود و هر نوع دیگر دست‌نخورده "
            "برمی‌گردد.\nمثال: B = "
            "convertStringsToChars(\"hello\")",
            (-1, -1), CAT),
        "convertContainedStringsToChars": (
            _convert("convertContainedStringsToChars",
                     _contained_to_chars),
            "B = convertContainedStringsToChars(A)\n"
            "آرایه‌های رشته‌ای را در هر ژرفای سلول یا "
            "ساختار به بردار نویسه‌ای/سلول بردارهای "
            "نویسه‌ای بدل می‌کند؛ بقیه دست‌نخورده "
            "برمی‌گردد.\nمثال: B = "
            "convertContainedStringsToChars({\"a\", 4})",
            (-1, -1), CAT),
    }
