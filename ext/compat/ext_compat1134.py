# -*- coding: utf-8 -*-
"""گام ۱۱۳۴ — خانوادهٔ categorical: بستن رده‌های D01 تا D17
فازینگ ۱۱۳۰ (لاین ۱ سازگاری، ۲۰۲۶-۱۲-۳۰). شاهد پیش از اصلاح،
همان اسکریپت fuzz/fuzz1130.py با بذر 11301130 روی همین ماشین:
۱۳٬۴۳۸ مورد، ۴۹٬۰۰۹ عنصر، ۳٬۰۶۰ ناهمخوانی در ۱۷ رده.

این ماژول در ترتیب الفبایی پیش از مالکان بعدی categorical
(ext_compat361 و مانند آن) می‌نشیند؛ پس صورت‌هایی که مالکشان
بیرون از هسته است با رهگیری Interpreter.call_named در همین‌جا
اصلاح می‌شوند و بقیه به زنجیرهٔ زیر سپرده می‌شود (الگوی
ext_compat1129): D01 جهت سطری countcats، D04 fillmissing روی
categorical، D12 flip و fliplr و flipud و rot90 و squeeze روی
شبکه‌ها، D13 شمارش سطری summary، D15 متن تهی نامعین در ساخت
categorical. رده‌های دیگر در هستهٔ mr.py بسته شدند.
محدودیت‌های صادقانه در notes/compat/compat1134-fa.md ثبت‌اند.
وابستگی تازه جز numpy و scipy نیست.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    StructArray = H["StructArray"]
    CategoricalArray = H["CategoricalArray"]

    import mr as _mr

    _ORIG = {}

    def delegate(it, name, args, requested):
        return _ORIG["call_named"](it, name, args, requested)

    def page_of(shape, flat):
        return [[flat[i + j * shape[0]]
                 for j in range(shape[1])]
                for i in range(shape[0])]

    def spawn_like(src, shape, flat):
        return src._spawn_shaped(page_of(shape, flat),
                                 shape[1])._as_nd(shape, flat)

    # ---- D01: countcats of a row vector is a row -------------
    def h_countcats(it, args, requested):
        if not args or not isinstance(args[0],
                                      CategoricalArray):
            return None
        c = args[0]
        if len(args) != 1 or len(c.shape) != 2 \
                or c.shape[0] != 1:
            return None
        flat = c.flat_column_major()
        counts = [float(flat.count(x)) for x in c.cats]
        if c.shape == (1, 1) \
                and getattr(c, "_scalar_col", False):
            return np.array([[x] for x in counts], dtype=float)
        return np.array([counts], dtype=float)

    # ---- D04: fillmissing on categorical ---------------------
    def h_fillmissing(it, args, requested):
        if not args or not isinstance(args[0],
                                      CategoricalArray):
            return None
        c = args[0]
        rest = list(args[1:])
        method = "constant"
        if rest and text_of(rest[0]) is not None:
            method = text_of(rest.pop(0)).strip().lower()
        fill_value = None
        if method == "constant":
            if not rest:
                raise EvalError(
                    "fillmissing: روش 'constant' مقدار پرکننده "
                    "می‌خواهد")
            fill_value = rest.pop(0)
        dim = None
        end_values = None
        i = 0
        while i < len(rest):
            key = text_of(rest[i])
            if key is not None and key.strip().lower() \
                    == "endvalues":
                if i + 1 >= len(rest):
                    raise EvalError(
                        "fillmissing: 'EndValues' مقدار می‌خواهد")
                end_values = rest[i + 1]
                i += 2
                continue
            if type(rest[i]) is np.ndarray \
                    and rest[i].size == 1 and dim is None:
                dim = int(rest[i].ravel()[0]) - 1
                if dim < 0:
                    raise EvalError(
                        "fillmissing: dim مثبت باشد")
                i += 1
                continue
            raise EvalError(
                f"fillmissing: گزینهٔ ناشناخته {rest[i]!r}")
        if method not in ("constant", "previous", "next",
                          "nearest"):
            raise EvalError(
                "fillmissing: برای categorical روش یکی از "
                "'constant' و 'previous' و 'next' و 'nearest' "
                "است")
        cats = list(c.cats)

        def as_category(v, what):
            if isinstance(v, CategoricalArray):
                flat = v.flat_column_major()
                if len(flat) != 1:
                    raise EvalError(
                        f"fillmissing: {what} یک رده باشد")
                return flat[0]
            text = text_of(v)
            if text is None:
                raise EvalError(
                    f"fillmissing: {what} نام رده یا categorical "
                    "تک‌عنصری باشد")
            return text.strip()

        def admit(name):
            """A fill name becomes a category: appended when
            unprotected, an error when protected or ordinal."""
            if name is None or name in cats:
                return name
            if c.ordinal or getattr(c, "protected", False):
                raise EvalError(
                    f"fillmissing: ردهٔ {name!r} در categorical "
                    "محافظت‌شده نیست؛ نخست addcats کن")
            cats.append(name)
            return name

        if method == "constant":
            fill_value = admit(as_category(fill_value,
                                           "مقدار پرکننده"))
        ends = None
        if end_values is not None:
            items = _mr._text_items(end_values)
            if isinstance(end_values, CategoricalArray):
                ends = [admit(x) for x in
                        end_values.flat_column_major()]
            elif items is not None:
                ends = [admit(x) for x in items[1]]
            else:
                ends = [admit(as_category(end_values,
                                          "EndValues"))]
            if len(ends) == 1:
                ends = ends * 2
            if len(ends) != 2:
                raise EvalError(
                    "fillmissing: EndValues یک یا دو مقدار دارد")
        shape = c.shape
        if dim is None:
            dim = _mr._first_nonsingleton(shape)
        flat = list(c.flat_column_major())
        strides, acc = [], 1
        for d in shape:
            strides.append(acc)
            acc *= d
        if dim >= len(shape):
            return spawn_like(c, shape, flat)
        rest_dims = [d for d in range(len(shape)) if d != dim]
        combos = [()]
        for d in rest_dims:
            combos = [cb + (k,) for k in range(shape[d])
                      for cb in combos]
        for combo in combos:
            base = sum(k * strides[d]
                       for k, d in zip(combo, rest_dims))
            line = [base + k * strides[dim]
                    for k in range(shape[dim])]
            vals = [flat[p] for p in line]
            if method == "constant":
                vals = [fill_value if x is None else x
                        for x in vals]
            elif method == "previous":
                last = ends[0] if ends else None
                out = []
                for x in vals:
                    if x is None:
                        out.append(last)
                    else:
                        last = x
                        out.append(x)
                vals = out
            elif method == "next":
                nxt = ends[1] if ends else None
                out = [None] * len(vals)
                for k in range(len(vals) - 1, -1, -1):
                    if vals[k] is None:
                        out[k] = nxt
                    else:
                        nxt = vals[k]
                        out[k] = vals[k]
                vals = out
            else:  # nearest: nearer defined neighbour wins;
                # a tie takes the previous value
                defined = [k for k, x in enumerate(vals)
                           if x is not None]
                out = list(vals)
                for k, x in enumerate(vals):
                    if x is not None:
                        continue
                    if not defined:
                        out[k] = ends[0] if ends else None
                    else:
                        best = min(defined,
                                   key=lambda j: (abs(j - k),
                                                  j > k))
                        out[k] = vals[best]
                vals = out
            for p, x in zip(line, vals):
                flat[p] = x
        out = spawn_like(c, shape, flat)
        if cats != list(c.cats):
            out.cats = cats
        return out

    # ---- D12: flip family and squeeze on grids ---------------
    def grid_of(args):
        if args and isinstance(args[0], _mr._GRID):
            return args[0]
        return None

    def flip_along(src, axis):
        shape = src.shape
        if axis >= len(shape):
            return src.copy()
        flat = src.flat_column_major()
        strides, acc = [], 1
        for d in shape:
            strides.append(acc)
            acc *= d
        out = [None] * len(flat)
        for idx, v in enumerate(flat):
            coords = list(np.unravel_index(idx, shape,
                                           order="F"))
            coords[axis] = shape[axis] - 1 - coords[axis]
            out[sum(k * s for k, s in zip(coords, strides))] = v
        return spawn_like(src, shape, out)

    def h_flip(it, args, requested):
        src = grid_of(args)
        if src is None:
            return None
        if len(args) > 2:
            raise EvalError("flip یک یا دو ورودی می‌گیرد")
        if len(args) == 2:
            axis = _mr._dim_arg("flip", args[1])
        else:
            axis = _mr._first_nonsingleton(src.shape)
        return flip_along(src, axis)

    def h_fliplr(it, args, requested):
        src = grid_of(args)
        return None if src is None else flip_along(src, 1)

    def h_flipud(it, args, requested):
        src = grid_of(args)
        return None if src is None else flip_along(src, 0)

    def h_rot90(it, args, requested):
        src = grid_of(args)
        if src is None:
            return None
        k = 1
        if len(args) > 1:
            k = int(_mr.scalar(args[1])) % 4
        shape = src.shape
        flat = src.flat_column_major()
        for _ in range(k):
            rows, cols = shape[0], shape[1]
            new_shape = (cols, rows) + shape[2:]
            strides, acc = [], 1
            for d in new_shape:
                strides.append(acc)
                acc *= d
            out = [None] * len(flat)
            for idx, v in enumerate(flat):
                coords = list(np.unravel_index(idx, shape,
                                               order="F"))
                moved = [cols - 1 - coords[1], coords[0]] \
                    + coords[2:]
                out[sum(m * s for m, s in zip(moved,
                                              strides))] = v
            shape, flat = new_shape, out
        return spawn_like(src, shape, flat)

    def h_squeeze(it, args, requested):
        src = grid_of(args)
        if src is None:
            return None
        shape = [d for d in src.shape if d != 1]
        if len(shape) < 2:
            shape = shape + [1] * (2 - len(shape))
            if src.shape[0] == 1 and src.size > 1:
                shape = [1, src.size]
            elif src.size > 1:
                shape = [src.size, 1]
        shape = tuple(shape)
        return spawn_like(src, shape,
                          src.flat_column_major())

    # ---- D13: summary of a row categorical -------------------
    def h_summary(it, args, requested):
        if not args or not isinstance(args[0],
                                      CategoricalArray):
            return None
        c = args[0]
        if len(args) != 1 or len(c.shape) != 2 \
                or c.shape[0] != 1:
            return None
        out = delegate(it, "summary", args, requested)
        if isinstance(out, StructArray) and out.data \
                and out.data[0]:
            elem = out.data[0][0]
            if isinstance(elem, dict) and "Counts" in elem:
                flat = c.flat_column_major()
                counts = [float(flat.count(x)) for x in c.cats]
                # a row vector's Counts is a row, the scalar
                # included; a transposed scalar's is a column
                # (fuzz1130 D13 oracle)
                elem["Counts"] = np.array(
                    [[x] for x in counts], dtype=float) \
                    if c.shape == (1, 1) and getattr(
                        c, "_scalar_col", False) else np.array(
                        [counts], dtype=float)
                if "NumMissing" in elem:
                    elem["NumMissing"] = _mr._scalar_array(
                        float(flat.count(None)))
        return out

    # ---- D15: empty text is undefined, never a category ------
    def h_categorical(it, args, requested):
        out = delegate(it, "categorical", args, requested)
        if not isinstance(out, CategoricalArray) \
                or "" not in out.cats:
            return out
        flat = [None if x == "" else x
                for x in out.flat_column_major()]
        fixed = spawn_like(out, out.shape, flat)
        fixed.cats = [x for x in out.cats if x != ""]
        return fixed

    HANDLERS = {
        "countcats": h_countcats,
        "fillmissing": h_fillmissing,
        "flip": h_flip,
        "fliplr": h_fliplr,
        "flipud": h_flipud,
        "rot90": h_rot90,
        "squeeze": h_squeeze,
        "summary": h_summary,
        "categorical": h_categorical,
    }

    if not getattr(_mr, "_compat1134_installed", False):
        _mr._compat1134_installed = True
        Interp = _mr.Interpreter
        orig_call_named = Interp.call_named
        _ORIG["call_named"] = orig_call_named

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            handler = HANDLERS.get(name)
            if handler is not None and guarded(self, name):
                out = handler(self, list(args), requested)
                if out is not None:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    return {}
