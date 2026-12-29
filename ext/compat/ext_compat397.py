"""Plan-2 step 397 (Lane 1): cell/struct defects D1-D15 of
fuzz394-fa.md (3783/15723 elements mismatched before).  Each
defect checked against the documented MathWorks contract
catalogued there; no catalogue claim contradicted the docs, so
none is rejected.  No new builtin names.  Two minimal mr.py
hooks: anonymous handles may return several outputs when the
body is a multi-output call (@(v) deal(v, v*2), D3), and ND
cell contents read/write C{i,j,k} (D10/D11).

- D1 cellfun string names: 'prodofsize' and the argument forms
  'size' (dim) / 'isclass' (classname) are documented; isreal
  of char is true (char has no imaginary part), so isreal
  itself accepts text/cell/struct/logical as true.
- D2 ErrorHandler in cellfun/structfun/arrayfun: the handler
  receives a struct identifier/message/index where index is
  the LINEAR index (MathWorks cellfun page), then the failing
  inputs; its outputs replace the failed call's.  arrayfun's
  handler now also catches raw indexing errors from inside
  the function, not only EvalError.
- D3 multiple outputs of cellfun/arrayfun/structfun are
  collected per output, UniformOutput true or false.
- D4 structfun uniform output is a COLUMN vector, one element
  per field; no fields gives 0x1.
- D5 arrayfun takes structure arrays (the documented example
  form) and, by the same any-array contract, cell/string/
  grid/object arrays element by element.
- D6 num2cell(A, dims) with a dims vector keeps those
  dimensions inside each cell; any array class works (char,
  string, cell, struct, ...); empty keeps its size.
- D7 cellstr preserves the size of a cellstr/string input and
  trims trailing spaces of char rows.
- D8 getfield/setfield {index} steps, nested field/{index}
  paths included.
- D9 isfield takes a string array of names (rmfield and
  orderfields accept one too, same documented name list).
- D10 struct2cell of an MxN struct array is the FxMxN ND
  cell; the 1xN / Mx1 folds the house already had stay.
- D11 cell(m,n,p) and cell([m n p]) ND constructors.
- D12 empty shapes: fieldnames/struct2cell of a fieldless
  struct are 0x1, cellfun of cell(0,3) is 0x3, mat2cell of
  zeros(0,3) with []/[1 2] is a 0x2 cell.
- D13 spfun function returning a scalar for every nonzero
  (the all-zero case) broadcasts, as sparse(i,j,scalar)
  does; other size mismatches still error.
- D14 cellfun uniform char scalars pack into a char array
  of the input size (rows joined as Taraz char rows are).
- D15 cell2mat({[],[]}) is the numeric [] and char+numeric
  mixing is an EvalError, never a raw Python leak.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    as_array = H["as_array"]
    scalar = H["scalar"]
    CellArray = H["CellArray"]
    StructArray = H["StructArray"]
    StringArray = H["StringArray"]
    SparseArray = H["SparseArray"]
    logical_scalar = H["logical_scalar"]
    empty_array = H["empty_array"]
    multi_out = H["multi_out"]

    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title
    FunctionHandle = _mr.FunctionHandle
    MultiOut = _mr.MultiOut
    ClassObject = _mr.ClassObject
    value_shape = _mr._value_shape
    copy_value = _mr._copy_value
    validate_field = _mr._validate_field_name
    text_items = _mr._text_items

    def entry(name, fn, note, arity=None):
        help_text = HELP.get(name)
        help_text = help_text + "\n" + note if help_text else note
        return (fn, help_text,
                arity if arity is not None
                else ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, "سلول‌آرایه"))

    # ------------------------------------------------ helpers
    def shape_of(v):
        return tuple(value_shape(v))

    def numel_of(v):
        n = 1
        for d in shape_of(v):
            n *= d
        return n

    def flat_of(v):
        """Elements in column-major order for grid-like values."""
        if isinstance(v, CellArray):
            return v.flat_column_major()
        if isinstance(v, (StructArray, StringArray)) or \
                hasattr(v, "flat_column_major"):
            return v.flat_column_major()
        raise EvalError("آرایهٔ شبکه‌ای نیست")

    def pack_cell(flat, shape):
        """CellArray from column-major flat contents + shape,
        empty and ND shapes included (D10/D12)."""
        shape = tuple(shape)
        if len(shape) > 2:
            page = [[flat[i + j * shape[0]]
                     for j in range(shape[1])]
                    for i in range(shape[0])] \
                if shape[0] and shape[1] else \
                [[] for _ in range(shape[0])]
            return CellArray(page, nd_shape=shape,
                             nd_flat=list(flat))
        rows, cols = shape
        if rows == 0:
            return CellArray([], ncols=cols)
        return CellArray([[flat[j * rows + i]
                           for j in range(cols)]
                          for i in range(rows)])

    def pack_uniform(name, flat, shape):
        """UniformOutput packing (D4/D12/D14): scalar numeric/
        logical into an array of shape, char scalars into a
        char array of shape, string scalars into a string
        array; empty keeps shape."""
        shape = tuple(shape)
        if not flat:
            return np.empty(shape, dtype=float)
        if all(type(v) is np.ndarray and v.size == 1
               for v in flat):
            if all(v.dtype == bool for v in flat):
                return np.array(
                    [bool(v.item()) for v in flat],
                    dtype=bool).reshape(shape, order="F")
            if any(np.iscomplexobj(v) for v in flat):
                return np.array(
                    [complex(v.item()) for v in flat],
                    dtype=complex).reshape(shape, order="F")
            return np.array(
                [float(v.item()) for v in flat],
                dtype=float).reshape(shape, order="F")
        if all(isinstance(v, str) and len(v) == 1 for v in flat):
            if len(shape) != 2:
                raise EvalError(
                    f"{name}: خروجی char چندبعدی نیست؛ "
                    "با 'UniformOutput', false سلول بگیر")
            rows, cols = shape
            return "\n".join(
                "".join(flat[j * rows + i] for j in range(cols))
                for i in range(rows))
        if all(isinstance(v, StringArray) and v.shape == (1, 1)
               for v in flat):
            if len(shape) != 2:
                raise EvalError(
                    f"{name}: آرایهٔ رشتهٔ چندبعدی پشتیبانی "
                    "نمی‌شود")
            rows, cols = shape
            if rows == 0:
                return StringArray([], ncols=cols)
            return StringArray(
                [[flat[j * rows + i].data[0][0]
                  for j in range(cols)] for i in range(rows)])
        raise EvalError(
            f"{name}: خروجی‌ها اسکالر نیستند؛ "
            "با 'UniformOutput', false سلول/ساختار بگیر")

    def parse_options(name, rest):
        """Trailing 'UniformOutput',tf / 'ErrorHandler',@h
        pairs (D2); an unknown trailing option is an error."""
        uniform, handler = True, None
        rest = list(rest)
        while len(rest) >= 2 and isinstance(rest[-2], str) \
                and rest[-2].lower() in ("uniformoutput",
                                         "errorhandler"):
            opt, value = rest[-2].lower(), rest[-1]
            rest = rest[:-2]
            if opt == "uniformoutput":
                if isinstance(value, str) or \
                        value_shape(value) != (1, 1):
                    raise EvalError(
                        f"{name}: مقدار UniformOutput باید "
                        "true یا false باشد")
                uniform = scalar(value) != 0
            else:
                if not isinstance(value, FunctionHandle):
                    raise EvalError(
                        f"{name}: ErrorHandler دستگیرهٔ "
                        "تابع است")
                handler = value
        if len(rest) >= 2 and isinstance(rest[-2], str) and \
                not isinstance(rest[-1], CellArray):
            # a trailing name-value pair that is neither known
            # option (cellfun('isclass',C,'double') never has
            # this shape: its pair is (cell, text))
            raise EvalError(
                f"{name}: گزینهٔ ناشناخته {rest[-2]!r}؛ "
                "'UniformOutput' و 'ErrorHandler' هست")
        return rest, uniform, handler

    def call_func(it, name, func, args, requested):
        if isinstance(func, FunctionHandle):
            out = it.call_handle(func, args, requested)
        elif isinstance(func, str):
            out = it.call_named(func, args, requested)
        else:
            raise EvalError(
                f"{name}: ورودی نخست دستگیرهٔ تابع (@f) "
                "یا نام تابع است")
        outs = list(out) if isinstance(out, MultiOut) else [out]
        if len(outs) < requested:
            raise EvalError(
                f"{name}: تابع {len(outs)} خروجی داد، "
                f"{requested} خواسته شد")
        return outs[:requested]

    def call_guarded(it, name, func, args, requested,
                     handler, linear_index):
        """One element call with the documented ErrorHandler
        contract (D2): handler(info, failing inputs...),
        info.index the linear index.  Raw Python errors from
        inside the function (indexing, arithmetic) are errors
        the handler catches, exactly as MATLAB catches them."""
        try:
            return call_func(it, name, func, args, requested)
        except Exception as err:  # noqa: BLE001 - handler input
            if handler is None:
                if isinstance(err, EvalError):
                    raise
                raise EvalError(str(err)) from None
            info = StructArray(
                ["identifier", "message", "index"], [[{
                    "identifier":
                        getattr(err, "identifier", "") or "",
                    "message":
                        getattr(err, "message", None)
                        or str(err),
                    "index": np.array([[float(linear_index)]]),
                }]])
            return call_func(it, name, handler,
                             [info] + list(args), requested)

    def collect(it, name, func, arg_lists, requested,
                handler):
        """arg_lists: per-element argument lists in
        column-major order; returns per-output flat lists."""
        collected = [[] for _ in range(requested)]
        for k, args in enumerate(arg_lists):
            outs = call_guarded(it, name, func, args,
                                requested, handler, k + 1)
            for q in range(requested):
                collected[q].append(outs[q])
        return collected

    def finish(it, name, collected, shape, uniform):
        if uniform:
            packed = [pack_uniform(name, c, shape)
                      for c in collected]
        else:
            packed = [pack_cell(c, shape) for c in collected]
        return multi_out(it, packed)

    # ------------------------------------------------ D1 isreal
    def isreal_value(v):
        if type(v) is np.ndarray:
            return not np.iscomplexobj(v)
        if isinstance(v, SparseArray):
            return not np.iscomplexobj(v.mat)
        # char/string/cell/struct/logical/handle/object: no
        # imaginary part storage, documented true
        return True

    def isreal(it, a):
        if len(a) != 1:
            raise EvalError("isreal یک ورودی می‌خواهد")
        if type(a[0]) is np.ndarray or \
                isinstance(a[0], SparseArray):
            return ORIG["isreal"](it, a)
        return logical_scalar(isreal_value(a[0]))

    # ------------------------------------------------ D1-D3/D12/D14 cellfun
    CELLFUN_NAMES = ("isempty", "islogical", "isreal",
                     "length", "ndims", "prodofsize",
                     "size", "isclass")

    def cellfun_name_value(it, name, v, extra):
        shape = shape_of(v)
        if name == "isempty":
            return logical_scalar(numel_of(v) == 0)
        if name == "islogical":
            return logical_scalar(
                (type(v) is np.ndarray and v.dtype == bool)
                or (isinstance(v, SparseArray)
                    and v.mat.dtype == bool))
        if name == "isreal":
            return logical_scalar(isreal_value(v))
        if name == "length":
            return np.array([[float(
                max(shape) if numel_of(v) else 0)]])
        if name == "ndims":
            return np.array([[float(max(2, len(shape)))]])
        if name == "prodofsize":
            return np.array([[float(numel_of(v))]])
        if name == "size":
            dim = extra
            return np.array([[float(
                shape[dim - 1] if dim <= len(shape) else 1)]])
        # isclass
        cls = ORIG["class"](it, [v])
        return logical_scalar(cls == extra)

    def cellfun(it, a):
        if len(a) < 2:
            raise EvalError(
                "cellfun دست‌کم دو ورودی می‌خواهد: "
                "cellfun(@f, C)")
        func, rest = a[0], list(a[1:])
        rest, uniform, handler = parse_options("cellfun", rest)
        requested = max(1, it._nout_stack[-1])
        if isinstance(func, str) and \
                func.lower() in CELLFUN_NAMES:
            name = func.lower()
            extra = None
            if name in ("size", "isclass"):
                if len(rest) != 2 or \
                        not isinstance(rest[0], CellArray):
                    raise EvalError(
                        f"cellfun('{name}',C,...) سلول و "
                        "آرگومانش را می‌خواهد")
                if name == "size":
                    d = scalar(rest[1]) \
                        if value_shape(rest[1]) == (1, 1) \
                        and not isinstance(rest[1], str) \
                        else None
                    if d is None or d != int(d) or d < 1:
                        raise EvalError(
                            "cellfun('size',C,dim): dim عدد "
                            "صحیح مثبت است")
                    extra = int(d)
                else:
                    extra = text_of(rest[1])
                    if extra is None:
                        raise EvalError(
                            "cellfun('isclass',C,'double'): "
                            "نام کلاس رشته است")
                cells = [rest[0]]
            else:
                if len(rest) != 1 or \
                        not isinstance(rest[0], CellArray):
                    raise EvalError(
                        f"cellfun('{name}',C) یک سلول‌آرایه "
                        "می‌خواهد")
                cells = rest
            if requested > 1:
                raise EvalError(
                    f"cellfun('{name}',...) یک خروجی دارد")
            shape = cells[0].shape
            arg_lists = [[v] for v in cells[0].flat_column_major()]

            def named(v):
                return cellfun_name_value(it, name, v, extra)

            collected = [[]]
            for k, args in enumerate(arg_lists):
                try:
                    collected[0].append(named(args[0]))
                except Exception as err:  # noqa: BLE001
                    if handler is None:
                        if isinstance(err, EvalError):
                            raise
                        raise EvalError(str(err)) from None
                    info = StructArray(
                        ["identifier", "message", "index"],
                        [[{"identifier":
                           getattr(err, "identifier", "") or "",
                           "message":
                           getattr(err, "message", None)
                           or str(err),
                           "index":
                           np.array([[float(k + 1)]])}]])
                    collected[0].append(call_func(
                        it, "cellfun", handler,
                        [info] + args, 1)[0])
            return finish(it, "cellfun", collected, shape,
                          uniform)
        if not rest or not all(isinstance(c, CellArray)
                               for c in rest):
            raise EvalError(
                "cellfun: ورودی‌های پس از تابع باید "
                "سلول‌آرایه باشند")
        shape = rest[0].shape
        if any(c.shape != shape for c in rest):
            raise EvalError(
                "cellfun: همهٔ سلول‌آرایه‌ها باید "
                "هم‌اندازه باشند")
        flats = [c.flat_column_major() for c in rest]
        arg_lists = [[f[k] for f in flats]
                     for k in range(len(flats[0]))]
        collected = collect(it, "cellfun", func, arg_lists,
                            requested, handler)
        return finish(it, "cellfun", collected, shape, uniform)

    # ------------------------------------------------ D2/D3/D5 arrayfun
    def arrayfun_shape(v):
        if isinstance(v, str):
            return (1, len(v))
        if type(v) is np.ndarray:
            return _mr._matlab_shape(v.shape)
        if isinstance(v, SparseArray):
            return tuple(v.shape)
        if hasattr(v, "shape") and hasattr(v, "data"):
            return tuple(v.shape)
        raise EvalError(
            "arrayfun: ورودی‌ها آرایه‌اند؛ عددی، char، "
            "string، ساختار، سلول یا شیء")

    def arrayfun_element(v, shape, k):
        """k-th element (0-based, column-major) as a scalar
        value of the same class."""
        if isinstance(v, str):
            return v[k] if v else ""
        if type(v) is np.ndarray:
            arr = v.reshape(shape) if v.shape != shape else v
            item = arr.ravel(order="F")[k]
            if arr.dtype == bool:
                return logical_scalar(bool(item))
            return _mr._scalar_array(item)
        if isinstance(v, SparseArray):
            dense = v.full()
            item = dense.ravel(order="F")[k]
            if dense.dtype == bool:
                return logical_scalar(bool(item))
            return _mr._scalar_array(item)
        if isinstance(v, CellArray):
            return CellArray([[v.flat_column_major()[k]]])
        if isinstance(v, StructArray):
            return StructArray(v.fields,
                               [[v.flat_column_major()[k]]])
        if isinstance(v, ClassObject):
            return ClassObject(v.cls,
                               [[v.flat_column_major()[k]]])
        if hasattr(v, "flat_column_major"):
            elem = v.flat_column_major()[k]
            spawn = getattr(v, "_spawn", None)
            if spawn is not None:
                return spawn([[elem]])
            return type(v)([[elem]])
        raise EvalError("arrayfun: ورودی آرایه نیست")

    def arrayfun(it, a):
        if len(a) < 2:
            raise EvalError(
                "arrayfun دست‌کم دو ورودی می‌خواهد: "
                "B = arrayfun(@f, A)")
        func, rest = a[0], list(a[1:])
        rest, uniform, handler = parse_options("arrayfun", rest)
        if not rest:
            raise EvalError("arrayfun دست‌کم یک آرایه می‌خواهد")
        shapes = [arrayfun_shape(v) for v in rest]
        if any(s != shapes[0] for s in shapes):
            raise EvalError(
                "arrayfun: همهٔ آرایه‌ها باید هم‌اندازه "
                "باشند: "
                + " در برابر ".join(str(s) for s in shapes))
        shape = shapes[0]
        total = 1
        for d in shape:
            total *= d
        requested = max(1, it._nout_stack[-1])
        arg_lists = [[arrayfun_element(v, shape, k)
                      for v in rest] for k in range(total)]
        collected = collect(it, "arrayfun", func, arg_lists,
                            requested, handler)
        return finish(it, "arrayfun", collected, shape, uniform)

    # ------------------------------------------------ D2-D4 structfun
    def structfun(it, a):
        if len(a) < 2:
            raise EvalError(
                "structfun دست‌کم دو ورودی می‌خواهد: "
                "structfun(@f, S)")
        func, rest = a[0], list(a[1:])
        rest, uniform, handler = parse_options("structfun",
                                               rest)
        if len(rest) != 1 or \
                not isinstance(rest[0], StructArray):
            raise EvalError(
                "structfun یک ساختار می‌خواهد: "
                "structfun(@f, S)")
        s = rest[0]
        requested = max(1, it._nout_stack[-1])
        if not uniform:
            # struct of the same fields/shape per output (the
            # struct-array form is the house extension the
            # catalogue records, kept)
            elems = s.flat_column_major()
            arg_lists = [[d[f]] for d in elems
                         for f in s.fields]
            collected = collect(it, "structfun", func,
                                arg_lists, requested, handler)
            packed = []
            for c in collected:
                rows, k = [], 0
                for i in range(s.shape[0]):
                    row = []
                    for j in range(s.shape[1]):
                        row.append({f: c[k + q]
                                    for q, f in
                                    enumerate(s.fields)})
                        k += len(s.fields)
                    rows.append(row)
                packed.append(StructArray(s.fields, rows))
            return multi_out(it, packed)
        if s.size != 1:
            raise EvalError(
                "structfun بدون UniformOutput روی ساختار "
                "تکی کار می‌کند؛ برای آرایهٔ ساختار "
                "'UniformOutput', false بگیر")
        arg_lists = [[s.data[0][0][f]] for f in s.fields]
        collected = collect(it, "structfun", func, arg_lists,
                            requested, handler)
        return finish(it, "structfun", collected,
                      (len(s.fields), 1), True)

    # ------------------------------------------------ D6 num2cell
    def slice_value(v, ranges):
        """Sub-array of v over per-dimension (start, stop)
        ranges, class preserved.  ranges may be shorter than
        the dimension count (trailing dims whole) or longer
        (singleton dims past the end)."""
        if type(v) is np.ndarray:
            shape = _mr._matlab_shape(v.shape)
            arr = v.reshape(shape) if v.shape != shape else v
            slices = []
            for d in range(len(shape)):
                if d < len(ranges):
                    slices.append(slice(ranges[d][0],
                                        ranges[d][1]))
                else:
                    slices.append(slice(None))
            out = arr[tuple(slices)]
            return np.array(out, copy=True)
        if isinstance(v, str):
            rows = v.split("\n")
            r0, r1 = ranges[0] if ranges else (0, len(rows))
            c0, c1 = ranges[1] if len(ranges) > 1 \
                else (0, max((len(r) for r in rows), default=0))
            picked = [r[c0:c1] for r in rows[r0:r1]]
            return "\n".join(picked)
        if isinstance(v, SparseArray):
            r0, r1 = ranges[0]
            c0, c1 = ranges[1] if len(ranges) > 1 \
                else (0, v.shape[1])
            return SparseArray(v.mat[r0:r1, c0:c1].tocsc())
        if isinstance(v, (CellArray, StructArray)) or \
                hasattr(v, "data"):
            if isinstance(v, CellArray) and \
                    v._nd_flat is not None:
                shape = v.shape
                flat = v._nd_flat
                out_shape = []
                for d in range(len(shape)):
                    if d < len(ranges):
                        out_shape.append(ranges[d][1]
                                         - ranges[d][0])
                    else:
                        out_shape.append(shape[d])
                contents = []
                total = 1
                for d in out_shape:
                    total *= d
                for k in range(total):
                    pos = list(np.unravel_index(
                        k, out_shape, order="F")) \
                        if total else []
                    src = [pos[d] + (ranges[d][0]
                                     if d < len(ranges) else 0)
                           for d in range(len(shape))]
                    contents.append(flat[int(
                        np.ravel_multi_index(src, shape,
                                             order="F"))])
                return pack_cell(contents, tuple(out_shape))
            r0, r1 = ranges[0]
            c0, c1 = ranges[1] if len(ranges) > 1 \
                else (0, v.shape[1])
            rows = [[copy_value(v.data[i][j])
                     for j in range(c0, c1)]
                    for i in range(r0, r1)]
            if isinstance(v, StructArray):
                return StructArray(v.fields, rows)
            if isinstance(v, CellArray):
                if r1 - r0 == 0:
                    return CellArray([], ncols=c1 - c0)
                return CellArray(rows)
            if isinstance(v, ClassObject):
                return ClassObject(v.cls, rows)
            spawn = getattr(v, "_spawn", None)
            if spawn is not None:
                out = spawn(rows)
                if not rows:
                    out._ncols = c1 - c0
                return out
            return type(v)(rows)
        # scalar of any other class (handle, object): itself
        return v

    def num2cell(it, a):
        if not a or len(a) > 2:
            raise EvalError(
                "num2cell یک یا دو ورودی می‌خواهد: "
                "C = num2cell(A, dims)")
        v = a[0]
        if isinstance(v, FunctionHandle):
            shape = (1, 1)
        elif isinstance(v, str):
            rows = v.split("\n")
            shape = (len(rows),
                     max((len(r) for r in rows), default=0))
            if v == "":
                shape = (0, 0)
        elif type(v) is np.ndarray:
            shape = _mr._matlab_shape(v.shape)
        elif hasattr(v, "shape"):
            shape = tuple(v.shape)
        else:
            raise EvalError("num2cell یک آرایه می‌خواهد")
        dims = []
        if len(a) == 2:
            d = a[1]
            if type(d) is np.ndarray and d.size == 0:
                dims = []
            elif type(d) is np.ndarray and \
                    d.dtype.kind in "biuf" and \
                    not np.iscomplexobj(d):
                for x in d.ravel():
                    if float(x) != int(x) or x < 1:
                        raise EvalError(
                            "num2cell: dims بعدهای صحیح "
                            "مثبت‌اند")
                    dims.append(int(x))
                if len(set(dims)) != len(dims):
                    raise EvalError(
                        "num2cell: dims تکراری نمی‌شود")
            else:
                raise EvalError(
                    "num2cell: dims اسکالر یا بردار بعد است: "
                    "num2cell(A, [1 2])")
        nd = max([len(shape)] + dims)
        full_shape = list(shape) + [1] * (nd - len(shape))
        out_shape = [1 if (d + 1) in dims else full_shape[d]
                     for d in range(nd)]
        while len(out_shape) > 2 and out_shape[-1] == 1:
            out_shape.pop()
        total = 1
        for d in out_shape:
            total *= d
        contents = []
        for k in range(total):
            pos = list(np.unravel_index(k, out_shape,
                                        order="F"))
            ranges = []
            for d in range(nd):
                if (d + 1) in dims:
                    ranges.append((0, full_shape[d]))
                else:
                    at = pos[d] if d < len(pos) else 0
                    ranges.append((at, at + 1))
            contents.append(slice_value(v, ranges))
        return pack_cell(contents, tuple(out_shape))

    # ------------------------------------------------ D7 cellstr
    def cellstr(it, a):
        if len(a) != 1:
            raise EvalError("cellstr یک ورودی می‌گیرد: "
                            "cellstr(x)")
        v = a[0]
        if isinstance(v, (_mr.CharArray, _mr.DateTimeArray,
                          _mr.DurationArray,
                          _mr.CalendarDurationArray)):
            # step 1061 (fuzz1057 D5/D6): char-matrix rows and
            # date/time texts are the core's documented form
            return ORIG["cellstr"](it, a)
        if isinstance(v, str):
            if v == "":
                return CellArray([[""]])
            return CellArray([[row.rstrip(" ")]
                              for row in v.split("\n")])
        if isinstance(v, CellArray):
            flat = v.flat_column_major()
            if not all(isinstance(x, str) for x in flat):
                raise EvalError(
                    "cellstr: سلول باید همه char باشد")
            return pack_cell(list(flat), v.shape)
        if isinstance(v, H["CategoricalArray"]):
            return pack_cell(
                [x if x is not None else ""
                 for x in v.flat_column_major()], v.shape)
        items = text_items(v)
        if items is None:
            raise EvalError(
                "cellstr: رشته یا آرایهٔ رشته می‌خواهد")
        shape, texts = items
        return pack_cell(
            [x if x is not None else "" for x in texts], shape)

    # ------------------------------------------------ D8 getfield/setfield
    def index_step(name, v):
        """{i} / {i,j} argument -> list of 1-based subscripts,
        or None when v is not an index cell."""
        if not isinstance(v, CellArray):
            return None
        flat = v.flat_column_major()
        if not flat or len(flat) > 3:
            raise EvalError(
                f"{name}: اندیس {{...}} یک تا سه زیرنویس "
                "می‌خواهد")
        subs = []
        for x in flat:
            if type(x) is not np.ndarray or x.size != 1 or \
                    np.iscomplexobj(x) or x.dtype == bool:
                raise EvalError(
                    f"{name}: زیرنویس {{...}} عدد صحیح "
                    "مثبت است")
            n = float(x.ravel()[0])
            if n != int(n) or n < 1:
                raise EvalError(
                    f"{name}: زیرنویس {{...}} عدد صحیح "
                    "مثبت است")
            subs.append(int(n))
        return subs

    def element_at(name, cur, subs):
        """The element of a struct/class/cell/grid array at
        1-based subscripts, as a scalar value of its class."""
        shape = shape_of(cur)
        if len(subs) == 1:
            lin = subs[0] - 1
            total = 1
            for d in shape:
                total *= d
            if lin >= total:
                raise EvalError(
                    f"{name}: اندیس عنصر بیرون از محدوده است")
            pos = list(np.unravel_index(lin, shape, order="F")) \
                if total else []
        else:
            pos = [s - 1 for s in subs]
            pos += [0] * (len(shape) - len(pos))
            if any(pos[d] >= shape[d]
                   for d in range(len(shape))):
                raise EvalError(
                    f"{name}: اندیس عنصر بیرون از محدوده است")
        if isinstance(cur, CellArray):
            return cur.flat_column_major()[
                int(np.ravel_multi_index(pos, shape,
                                         order="F"))]
        if isinstance(cur, StructArray):
            return StructArray(
                cur.fields, [[cur.data[pos[0]][pos[1]]]])
        if isinstance(cur, ClassObject):
            return ClassObject(
                cur.cls, [[cur.data[pos[0]][pos[1]]]])
        if hasattr(cur, "flat_column_major"):
            elem = cur.flat_column_major()[
                int(np.ravel_multi_index(pos, shape,
                                         order="F"))]
            spawn = getattr(cur, "_spawn", None)
            return spawn([[elem]]) if spawn is not None \
                else type(cur)([[elem]])
        raise EvalError(
            f"{name}: اندیس {{...}} روی ساختار یا سلول "
            "می‌نشیند")

    def getfield(it, a):
        if len(a) < 2:
            raise EvalError("getfield دست‌کم دو ورودی می‌خواهد")
        if not isinstance(a[0], (StructArray, ClassObject)):
            raise EvalError("getfield: یک ساختار می‌خواهد")
        cur = a[0]
        for step in a[1:]:
            subs = index_step("getfield", step)
            if subs is not None:
                cur = element_at("getfield", cur, subs)
            elif type(step) is np.ndarray and step.size == 1 \
                    and not np.iscomplexobj(step):
                # the house numeric-index form, kept
                cur = element_at("getfield", cur,
                                 [int(scalar(step))])
            elif isinstance(step, str):
                validate_field(step, "getfield")
                if not isinstance(cur, (StructArray,
                                        ClassObject)) or \
                        cur.size != 1:
                    raise EvalError(
                        "getfield: فیلد روی ساختار/شیء تکی "
                        "خوانده می‌شود؛ اندیس عنصر بده: "
                        "getfield(S,{i},'x')")
                cur = it._field_value(cur, step)
            else:
                raise EvalError(
                    "getfield: گام مسیر نام فیلد یا {اندیس} "
                    "است")
        return cur

    def setfield(it, a):
        if len(a) < 3:
            raise EvalError("setfield دست‌کم سه ورودی می‌خواهد")
        if not isinstance(a[0], (StructArray, ClassObject)):
            raise EvalError("setfield: یک ساختار می‌خواهد")
        cur, steps = a[0], []
        for step in a[1:-1]:
            subs = index_step("setfield", step)
            if subs is not None:
                if isinstance(cur, CellArray):
                    steps.append(("cell", [("num", float(s))
                                           for s in subs]))
                    try:
                        cur = element_at("setfield", cur, subs)
                    except EvalError:
                        cur = empty_array()
                else:
                    steps.append(("index", [("num", float(s))
                                            for s in subs]))
                    try:
                        cur = element_at("setfield", cur, subs)
                    except EvalError:
                        cur = StructArray(
                            getattr(cur, "fields", []), [[{}]])
            elif type(step) is np.ndarray and step.size == 1 \
                    and not np.iscomplexobj(step):
                steps.append(("index",
                              [("num", float(scalar(step)))]))
                try:
                    cur = element_at(
                        "setfield", cur, [int(scalar(step))])
                except EvalError:
                    cur = StructArray(
                        getattr(cur, "fields", []), [[{}]])
            elif isinstance(step, str):
                validate_field(step, "setfield")
                steps.append(("field", step))
                if isinstance(cur, (StructArray, ClassObject)) \
                        and cur.size == 1:
                    try:
                        cur = it._field_value(cur, step)
                    except EvalError:
                        cur = empty_array()
                else:
                    cur = empty_array()
            else:
                raise EvalError(
                    "setfield: گام مسیر نام فیلد یا {اندیس} "
                    "است")
        if not steps:
            raise EvalError("setfield نام فیلد می‌خواهد")
        return it._assign_path(a[0], steps, a[-1])

    # ------------------------------------------------ D9/D12 field names
    def name_list(name, v):
        """(shape, names column-major) for char / cellstr /
        string array, else None."""
        if isinstance(v, str):
            return (1, 1), [v]
        items = text_items(v)
        if items is None:
            return None
        return items

    def fieldnames(it, a):
        if len(a) != 1:
            raise EvalError(
                "fieldnames یک ورودی می‌خواهد: fieldnames(S)")
        if isinstance(a[0], StructArray) and not a[0].fields:
            return CellArray([], ncols=1)
        return ORIG["fieldnames"](it, a)

    def isfield(it, a):
        if len(a) != 2:
            raise EvalError(
                "isfield دو ورودی می‌خواهد: isfield(S,'x')")
        if isinstance(a[0], ClassObject):
            fields = list(a[0].cls.props)
        elif isinstance(a[0], StructArray):
            fields = a[0].fields
        else:
            raise EvalError("isfield: یک ساختار می‌خواهد")
        got = name_list("isfield", a[1])
        if got is None:
            raise EvalError(
                "isfield: نام فیلد یا سلول/آرایهٔ رشتهٔ "
                "نام‌ها می‌خواهد")
        shape, names = got
        vals = [bool(n is not None and n in fields)
                for n in names]
        if isinstance(a[1], str):
            return logical_scalar(vals[0])
        if not vals:
            return np.empty(shape, dtype=bool)
        return np.array(vals, dtype=bool).reshape(shape,
                                                  order="F")

    def rmfield(it, a):
        if len(a) == 2 and isinstance(a[1], StringArray):
            shape, names = name_list("rmfield", a[1])
            if any(n is None for n in names):
                raise EvalError("rmfield: نام فیلد گمشده نیست")
            return ORIG["rmfield"](
                it, [a[0], CellArray([[n] for n in names])])
        return ORIG["rmfield"](it, a)

    def orderfields(it, a):
        if len(a) == 2 and isinstance(a[1], StringArray):
            shape, names = name_list("orderfields", a[1])
            if any(n is None for n in names):
                raise EvalError(
                    "orderfields: نام فیلد گمشده نیست")
            return ORIG["orderfields"](
                it, [a[0], CellArray([[n] for n in names])])
        return ORIG["orderfields"](it, a)

    # ------------------------------------------------ D10/D12 struct2cell
    def struct2cell(it, a):
        if len(a) != 1 or not isinstance(a[0], StructArray):
            raise EvalError(
                "struct2cell یک ساختار می‌خواهد: "
                "struct2cell(S)")
        s = a[0]
        rows, cols = s.shape
        nf = len(s.fields)
        if rows > 1 and cols > 1:
            flat = []
            for j in range(cols):
                for i in range(rows):
                    for f in s.fields:
                        flat.append(copy_value(s.data[i][j][f]))
            return pack_cell(flat, (nf, rows, cols))
        if nf == 0:
            # fieldless: 0x1 for a scalar struct (D12); an
            # empty struct array keeps its folded extent
            return pack_cell([], (0, max(rows, cols, 1)
                                  if s.size else 1))
        elems = s.flat_column_major()
        flat = [copy_value(d[f]) for d in elems
                for f in s.fields]
        # pack_cell wants column-major over (nf, n): element
        # outer, field inner is exactly that order
        return pack_cell(flat, (nf, len(elems)))

    # ------------------------------------------------ D11 cell ND
    def cell_ctor(it, a):
        if not a:
            raise EvalError(
                "cell دست‌کم یک ورودی می‌خواهد: cell(n) یا "
                "cell(m,n) یا cell(m,n,p)")
        if len(a) == 1 and type(a[0]) is np.ndarray and \
                a[0].size != 1:
            raw = list(a[0].ravel())
            if a[0].dtype == bool or np.iscomplexobj(a[0]):
                raise EvalError("cell: ابعاد باید عدد صحیح باشد")
        else:
            raw = []
            for x in a:
                if type(x) is not np.ndarray or x.size != 1 or \
                        x.dtype == bool or np.iscomplexobj(x):
                    raise EvalError(
                        "cell: هر بعد اسکالر صحیح است: "
                        "cell(m,n) یا cell([m n])")
                raw.append(float(x.ravel()[0]))
        dims = []
        for x in raw:
            if float(x) != int(x):
                raise EvalError("cell: ابعاد باید عدد صحیح باشد")
            dims.append(int(x))
        if len(dims) == 1:
            dims = [dims[0], dims[0]]
        if min(dims) < 0:
            raise EvalError("cell: ابعاد منفی معنا ندارد")
        while len(dims) > 2 and dims[-1] == 1:
            dims.pop()
        total = 1
        for d in dims:
            total *= d
        flat = [empty_array() for _ in range(total)]
        return pack_cell(flat, tuple(dims))

    # ------------------------------------------------ D13 spfun
    def spfun(it, a):
        if len(a) != 2:
            raise EvalError(
                "spfun دو ورودی می‌خواهد: F = spfun(func,S)")
        from scipy import sparse as _sp
        func = a[0]
        if not isinstance(func, (FunctionHandle, str)):
            raise EvalError(
                "spfun: ورودی نخست دستگیرهٔ تابع (@f) یا "
                "نام تابع است")
        if isinstance(a[1], SparseArray):
            mat = a[1].mat.tocoo()
        else:
            if isinstance(a[1], str) or \
                    not hasattr(a[1], "shape"):
                raise EvalError(
                    "spfun: S ماتریس عددی دوبعدی باشد")
            arr = as_array(a[1])
            if isinstance(arr, str) or arr.ndim > 2:
                raise EvalError(
                    "spfun: S ماتریس عددی دوبعدی باشد")
            mat = _sp.coo_matrix(arr)
        if mat.nnz == 0:
            return SparseArray(np.zeros(mat.shape,
                                        dtype=mat.dtype))
        out = call_func(it, "spfun", func,
                        [np.asarray(mat.data).reshape(1, -1)],
                        1)[0]
        if isinstance(out, SparseArray):
            vals = out.full().ravel()
        elif type(out) is np.ndarray:
            vals = out.ravel()
        else:
            raise EvalError(
                "spfun: تابع باید برای هر ناصفر یک مقدار "
                "عددی برگرداند")
        if vals.size == 1 and mat.nnz > 1:
            # a constant function (the all-zero case, D13)
            # broadcasts over the nonzeros, as
            # sparse(i,j,scalar) does
            vals = np.repeat(vals, mat.nnz)
        if vals.size != mat.nnz:
            raise EvalError(
                "spfun: تابع باید برای هر ناصفر یک مقدار "
                "برگرداند")
        return SparseArray(_sp.coo_matrix(
            (vals, (mat.row, mat.col)),
            shape=mat.shape).tocsc())

    # ------------------------------------------------ D15 cell2mat
    def cell2mat(it, a):
        if len(a) == 1 and isinstance(a[0], CellArray):
            flat = a[0].flat_column_major()
            if flat and all(type(v) is np.ndarray
                            and v.size == 0 for v in flat):
                return empty_array()
            has_char = any(isinstance(v, str) for v in flat)
            has_other = any(
                not isinstance(v, str)
                and not (type(v) is np.ndarray and v.size == 0)
                for v in flat)
            if has_char and has_other:
                raise EvalError(
                    "cell2mat: خانه‌های char و عددی با هم "
                    "چسبانده نمی‌شوند")
            if any(isinstance(v, (StructArray, StringArray,
                                  ClassObject))
                   or hasattr(v, "flat_column_major")
                   and not isinstance(v, CellArray)
                   for v in flat):
                raise EvalError(
                    "cell2mat: این خانه‌ها ماتریس نمی‌شوند")
        return ORIG["cell2mat"](it, a)

    # ------------------------------------------------ D12 mat2cell
    def mat2cell(it, a):
        out = ORIG["mat2cell"](it, a)
        if isinstance(out, CellArray) and out.size == 0 \
                and len(a) >= 2:
            def dist_len(d):
                if type(d) is np.ndarray:
                    return int(d.size)
                return None
            rows = dist_len(a[1])
            cols = dist_len(a[2]) if len(a) > 2 else 1
            if rows is not None and cols is not None and \
                    out.shape != (rows, cols):
                return pack_cell([], (rows, cols))
        return out

    return {
        "cellfun": entry(
            "cellfun", cellfun,
            "نام‌های رشته‌ای مستند isempty/islogical/isreal/"
            "length/ndims/prodofsize و صورت‌های آرگومان‌دار "
            "cellfun('size',C,dim) و cellfun('isclass',C,"
            "'double')؛ گزینهٔ 'ErrorHandler',@h با ساختار "
            "identifier/message/index (اندیس خطی)؛ خروجی "
            "چندگانه گرد می‌آید و خروجی char یکدست char "
            "هم‌اندازهٔ ورودی است.",
            arity=(-1, -1)),
        "arrayfun": entry(
            "arrayfun", arrayfun,
            "آرایهٔ ساختار و سلول و string نیز ورودی است؛ "
            "'ErrorHandler',@h خطای درون تابع را با اندیس "
            "خطی می‌گیرد؛ خروجی چندگانه گرد می‌آید.",
            arity=(-1, -1)),
        "structfun": entry(
            "structfun", structfun,
            "خروجی یکدست بردار ستونی به شمار فیلدهاست؛ "
            "'ErrorHandler',@h و خروجی چندگانه دارد.",
            arity=(-1, -1)),
        "isreal": entry(
            "isreal", isreal,
            "char و string و سلول و ساختار حقیقی‌اند: "
            "isreal('a') درست است."),
        "num2cell": entry(
            "num2cell", num2cell,
            "num2cell(A,[1 2]) بعدهای نام‌برده را درون هر "
            "خانه نگه می‌دارد و برای هر کلاس آرایه کار "
            "می‌کند؛ تهی اندازه‌اش را نگه می‌دارد."),
        "cellstr": entry(
            "cellstr", cellstr,
            "اندازهٔ ورودی سلول‌رشته و string می‌ماند و "
            "فاصلهٔ پایانی سطرهای char بریده می‌شود."),
        "getfield": entry(
            "getfield", getfield,
            "صورت اندیس‌دار getfield(S,{i},'x') و مسیر "
            "تودرتو با {k} در سلول مستند است."),
        "setfield": entry(
            "setfield", setfield,
            "صورت اندیس‌دار setfield(S,{i},'x',v) و مسیر "
            "تودرتو با {k} در سلول مستند است."),
        "isfield": entry(
            "isfield", isfield,
            "نام‌ها آرایهٔ string نیز می‌توانند باشند: "
            "isfield(S,string({'a','z'}))"),
        "rmfield": entry(
            "rmfield", rmfield,
            "نام‌ها آرایهٔ string نیز می‌توانند باشند."),
        "orderfields": entry(
            "orderfields", orderfields,
            "ترتیب آرایهٔ string نام‌ها نیز می‌تواند باشد."),
        "fieldnames": entry(
            "fieldnames", fieldnames,
            "ساختار بی‌فیلد سلول 0x1 می‌دهد."),
        "struct2cell": entry(
            "struct2cell", struct2cell,
            "آرایهٔ ساختار MxN سلول سه‌بعدی FxMxN می‌دهد؛ "
            "ساختار بی‌فیلد 0x1 است."),
        "cell": entry(
            "cell", cell_ctor,
            "cell(m,n,p) و cell([m n p]) سلول چندبعدی "
            "می‌سازد.",
            arity=(-1, 1)),
        "spfun": entry(
            "spfun", spfun,
            "تابعی که برای همهٔ ناصفرها یک مقدار ثابت "
            "(از جمله صفر) برمی‌گرداند روی ناصفرها پخش "
            "می‌شود."),
        "cell2mat": entry(
            "cell2mat", cell2mat,
            "cell2mat({[],[]}) همان [] عددی است و آمیختن "
            "char و عدد خطاست."),
        "mat2cell": entry(
            "mat2cell", mat2cell,
            "برش تهی اندازهٔ سلول را نگه می‌دارد: "
            "mat2cell(zeros(0,3),[],[1 2]) سلول 0x2 است."),
    }
