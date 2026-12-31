"""Phase 367: string extraction/padding (contains/replace/split exist).

extractBetween/extractAfter/extractBefore, insertAfter/insertBefore,
pad and reverse. Input may be char, a string scalar/array or a cell
array of text; the output keeps the same kind and shape. A boundary
that is not found yields '' (extraction) or the unchanged text
(insertion), never an error.

Plan-2 step 218 (classes 6-8, differential fuzz fuzz_218.py):
boundaries may also be numeric positions (scalar or the same size
as str) or same-size text arrays (per-element patterns);
extractBetween takes the 'Boundaries','inclusive'/'exclusive'
name-value (text boundaries exclude by default, numeric positions
include); insertBefore/After take a pattern or a position; pad
takes the documented forms -- pad(str), pad(str,side),
pad(str,side,padCharacter), pad(str,width), pad(str,width,side),
pad(str,width,padCharacter), pad(str,width,side,padCharacter) --
with the default width the longest element; missing elements
propagate through the whole family instead of erroring.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]

    def texts(a, name):
        """Return (grid of str/None, rebuild(grid)->value);
        missing elements stay None in the grid."""
        CharArray = H.get("CharArray")
        if CharArray is not None and isinstance(a, CharArray):
            # Step 1341 (fuzz1320 D17): a char matrix is one
            # text per row (trailing blank padding trimmed, as
            # string() converts); reverse/extract/pad act per
            # row and the result stays a char matrix.
            return [[row.rstrip()] for row in a.rows], \
                lambda g: CharArray(
                    [r[0] if r and r[0] is not None else ""
                     for r in g])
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
                    ct = H["text_of"](c)
                    if ct is None:
                        raise EvalError(
                            f"{name}: سلول‌ها باید رشته باشند")
                    out.append(ct)
                grid.append(out)
            shape = a.shape
            return grid, lambda g: CellArray(
                [[("" if x is None else x) for x in row]
                 for row in g],
                ncols=shape[1] if not g else None)
        raise EvalError(
            f"{name}: ورودی باید رشته یا سلول رشته‌ای باشد")

    def shape_of(grid):
        return (len(grid), len(grid[0]) if grid else 0)

    def boundary_grid(a, name, what, shape):
        """('text'|'pos', grid broadcast to shape).  A boundary
        is text (scalar or same size as str, per-element
        patterns) or numeric positions (scalar or same size)."""
        if type(a) is np.ndarray:
            if a.dtype == bool or np.iscomplexobj(a):
                raise EvalError(
                    f"{name}: {what} رشته یا موقعیت عددی باشد")
            arr = a.reshape((a.shape[0], a.shape[1])
                            if a.ndim == 2 else (1, a.size))
            grid = [[float(x) for x in row] for row in arr]
            kind = "pos"
        else:
            grid, _ = texts(a, name)
            kind = "text"
        gshape = shape_of(grid)
        if gshape == (1, 1):
            return kind, [[grid[0][0]] * shape[1]
                          for _ in range(shape[0])]
        if gshape == shape:
            return kind, grid
        raise EvalError(
            f"{name}: {what} اسکالر یا هم‌اندازهٔ str است "
            f"({shape[0]}x{shape[1]})")

    def check_pos(name, pos, lo, hi):
        if pos != int(pos) or not lo <= pos <= hi:
            raise EvalError(
                f"{name}: موقعیت عدد صحیح میان {lo} و {hi} "
                "باشد")
        return int(pos)

    def extract_side(after):
        name = "extractAfter" if after else "extractBefore"

        def fn(it, a):
            if len(a) != 2:
                raise EvalError(
                    f"{name} دو ورودی می‌خواهد: "
                    f"s = {name}(str, pat)")
            grid, rebuild = texts(a[0], name)
            kind, bounds = boundary_grid(
                a[1], name, "الگو", shape_of(grid))
            out = []
            for i, row in enumerate(grid):
                orow = []
                for j, s in enumerate(row):
                    b = bounds[i][j]
                    if s is None or b is None:
                        orow.append(None)
                    elif kind == "pos":
                        p = check_pos(name, b, 1, len(s) + 1)
                        orow.append(s[p:] if after
                                    else s[:p - 1])
                    elif b == "":
                        raise EvalError(
                            f"{name}: الگو باید رشتهٔ ناتهی "
                            "باشد")
                    else:
                        k = s.find(b)
                        if k < 0:
                            orow.append("")
                        elif after:
                            orow.append(s[k + len(b):])
                        else:
                            orow.append(s[:k])
                out.append(orow)
            return rebuild(out)
        return fn

    def extract_between(it, a):
        if len(a) not in (3, 5):
            raise EvalError(
                "extractBetween سه ورودی می‌خواهد: "
                "s = extractBetween(str, start, end)")
        bounds_opt = None
        if len(a) == 5:
            key = H["text_of"](a[3])
            val = H["text_of"](a[4])
            if key is None or key.lower() != "boundaries" \
                    or val is None or val.lower() not in (
                        "inclusive", "exclusive"):
                raise EvalError(
                    "extractBetween: 'Boundaries' یکی از "
                    "'inclusive'، 'exclusive' است")
            bounds_opt = val.lower()
        grid, rebuild = texts(a[0], "extractBetween")
        shape = shape_of(grid)
        skind, starts = boundary_grid(
            a[1], "extractBetween", "مرز آغاز", shape)
        ekind, ends = boundary_grid(
            a[2], "extractBetween", "مرز پایان", shape)
        if skind != ekind:
            raise EvalError(
                "extractBetween: مرز آغاز و پایان هر دو رشته "
                "یا هر دو موقعیت عددی باشند")
        inclusive = bounds_opt == "inclusive" \
            if bounds_opt else skind == "pos"

        def matches(s, lo, hi):
            """Every non-overlapping start/end pair in s, in
            order (step 1357, fuzz1353 D04+N06): documented
            extractBetween returns all matches expanding in
            the first dimension, unlike extractBefore's first
            occurrence.  Numeric positions give one result.
            No match keeps the existing single '' element
            (its documented shape is oracle-uncertain O03)."""
            if s is None or lo is None or hi is None:
                return [None]
            if skind == "pos":
                lo = check_pos("extractBetween", lo, 1, len(s))
                hi = check_pos("extractBetween", hi, lo, len(s))
                return [s[lo - 1:hi] if inclusive
                        else s[lo:hi - 1]]
            if lo == "" or hi == "":
                raise EvalError(
                    "extractBetween: مرزها باید رشتهٔ "
                    "ناتهی باشند")
            vals, pos = [], 0
            while True:
                k = s.find(lo, pos)
                if k < 0:
                    break
                m = s.find(hi, k + len(lo))
                if m < 0:
                    break
                vals.append(s[k:m + len(hi)] if inclusive
                            else s[k + len(lo):m])
                pos = m + len(hi)
            return vals if vals else [""]

        CharArray = H.get("CharArray")
        if shape == (1, 1) and not (
                CharArray is not None
                and isinstance(a[0], CharArray)):
            # Scalar text: matches form a column.  Documented
            # output kind: string array for string input,
            # otherwise a cell array of character vectors --
            # so even a single char-vector match is a 1x1
            # cell (N06), never plain char.
            vals = matches(grid[0][0], starts[0][0], ends[0][0])
            if isinstance(a[0], StringArray):
                return StringArray([[v] for v in vals])
            return CellArray(
                [[("" if v is None else v)] for v in vals])
        # Non-scalar input (string array, cellstr, char
        # matrix) keeps its shape with one result per
        # element, as before; multi-match expansion inside
        # array elements is oracle-uncertain (fuzz1353 O03).
        out = []
        for i, row in enumerate(grid):
            out.append([matches(s, starts[i][j], ends[i][j])[0]
                        for j, s in enumerate(row)])
        return rebuild(out)

    def insert(after):
        name = "insertAfter" if after else "insertBefore"

        def fn(it, a):
            if len(a) != 3:
                raise EvalError(
                    f"{name} سه ورودی می‌خواهد: "
                    f"s = {name}(str, pat, new)")
            grid, rebuild = texts(a[0], name)
            shape = shape_of(grid)
            kind, bounds = boundary_grid(
                a[1], name, "الگو", shape)
            nkind, news = boundary_grid(
                a[2], name, "متن تازه", shape)
            if nkind != "text":
                raise EvalError(
                    f"{name}: متن تازه باید رشته باشد")
            out = []
            for i, row in enumerate(grid):
                orow = []
                for j, s in enumerate(row):
                    b, new = bounds[i][j], news[i][j]
                    if s is None or b is None or new is None:
                        orow.append(None)
                    elif kind == "pos":
                        p = check_pos(
                            name, b, 1,
                            len(s) + (0 if after else 1))
                        at = p if after else p - 1
                        orow.append(s[:at] + new + s[at:])
                    elif b == "":
                        raise EvalError(
                            f"{name}: الگو باید رشتهٔ ناتهی "
                            "باشد")
                    else:
                        k = s.find(b)
                        if k < 0:
                            orow.append(s)
                        else:
                            at = k + len(b) if after else k
                            orow.append(s[:at] + new + s[at:])
                out.append(orow)
            return rebuild(out)
        return fn

    def pad(it, a):
        if not a or len(a) > 4:
            raise EvalError(
                "pad صورتش pad(str)، pad(str, side)، "
                "pad(str, width) یا pad(str, width, side, "
                "padCharacter) است")
        grid, rebuild = texts(a[0], "pad")
        width, side, pad_char = None, "right", " "
        rest = list(a[1:])
        if rest and type(rest[0]) is np.ndarray:
            try:
                w = float(H["scalar"](rest.pop(0)))
            except EvalError:
                raise EvalError(
                    "pad: پهنا باید عدد صحیح نامنفی باشد") \
                    from None
            if w != int(w) or w < 0:
                raise EvalError(
                    "pad: پهنا باید عدد صحیح نامنفی باشد")
            width = int(w)
        for extra in rest:
            t = H["text_of"](extra)
            if t is None:
                raise EvalError(
                    "pad: side و نویسهٔ پرکننده رشته باشند")
            if t.lower() in ("left", "right", "both"):
                side = t.lower()
            elif len(t) == 1:
                pad_char = t
            else:
                raise EvalError(
                    "pad: سمت یکی از 'left'، 'right'، "
                    "'both' است و نویسهٔ پرکننده یک نویسه")
        if width is None:
            width = max((len(s) for row in grid for s in row
                         if s is not None), default=0)

        def one(s):
            if s is None:
                return None
            missing = width - len(s)
            if missing <= 0:
                return s
            if side == "right":
                return s + pad_char * missing
            if side == "left":
                return pad_char * missing + s
            left = missing // 2
            return pad_char * left + s \
                + pad_char * (missing - left)
        return rebuild([[one(s) for s in row] for row in grid])

    def reverse(it, a):
        if len(a) != 1:
            raise EvalError(
                "reverse یک ورودی می‌خواهد: s = reverse(str)")
        grid, rebuild = texts(a[0], "reverse")
        return rebuild([[None if s is None else s[::-1]
                         for s in row] for row in grid])

    cat = "متن و رشته"
    note = " ورودی سلول رشته‌ای هم پذیرفته است و همان شکل برمی‌گردد."
    return {
        "extractBetween": (extract_between,
                           "s = extractBetween(str, start, end)\n"
                           "همهٔ متن‌های میان جفت‌های start و end به‌صورت "
                           "ستونی؛ مرزها رشته یا موقعیت عددی‌اند (اسکالر "
                           "یا هم‌اندازهٔ str) و 'Boundaries','inclusive' "
                           "مرزها را هم می‌آورد. خروجی برای ورودی رشته‌ای "
                           "آرایهٔ رشته‌ای و وگرنه سلول‌آرایه است. اگر "
                           "مرزی یافت نشود رشتهٔ تهی است."
                           + note + "\n"
                           "مثال: s = extractBetween('a[42]b', '[', ']')",
                           (-1, 1), cat),
        "extractAfter": (extract_side(True),
                         "s = extractAfter(str, pat)\n"
                         "متن پس از نخستین pat؛ pat رشته یا موقعیت "
                         "عددی است (اسکالر یا هم‌اندازهٔ str). اگر "
                         "یافت نشود رشتهٔ تهی است." + note + "\n"
                         "مثال: s = extractAfter('key=value', '=')",
                         (2, 1), cat),
        "extractBefore": (extract_side(False),
                          "s = extractBefore(str, pat)\n"
                          "متن پیش از نخستین pat؛ pat رشته یا موقعیت "
                          "عددی است (اسکالر یا هم‌اندازهٔ str). اگر "
                          "یافت نشود رشتهٔ تهی است." + note + "\n"
                          "مثال: s = extractBefore('key=value', '=')",
                          (2, 1), cat),
        "insertAfter": (insert(True),
                        "s = insertAfter(str, pat, new)\n"
                        "درج new پس از نخستین pat؛ pat رشته یا موقعیت "
                        "عددی است. اگر pat یافت نشود متن دست‌نخورده "
                        "برمی‌گردد." + note + "\n"
                        "مثال: s = insertAfter('ab', 'a', 'X')",
                        (3, 1), cat),
        "insertBefore": (insert(False),
                         "s = insertBefore(str, pat, new)\n"
                         "درج new پیش از نخستین pat؛ pat رشته یا "
                         "موقعیت عددی است. اگر pat یافت نشود متن "
                         "دست‌نخورده برمی‌گردد." + note + "\n"
                         "مثال: s = insertBefore('ab', 'b', 'X')",
                         (3, 1), cat),
        "pad": (pad,
                "s = pad(str, width, side, padCharacter)\n"
                "پرکردن تا پهنای width؛ بی‌width تا بلندترین عنصر "
                "پر می‌شود. side پیش‌فرض 'right' و 'left' و 'both' "
                "هم هست و نویسهٔ پرکننده پیش‌فرض فاصله است. متن "
                "بلندتر دست‌نخورده می‌ماند." + note + "\n"
                "مثال: s = pad('42', 5, 'left')",
                (-1, 1), cat),
        "reverse": (reverse,
                    "s = reverse(str)\n"
                    "وارونهٔ نویسه‌به‌نویسهٔ رشته؛ missing گمشده "
                    "می‌ماند." + note + "\n"
                    "مثال: s = reverse('abc')",
                    (1, 1), cat),
    }
