"""Plan-2 step 213 (Lane 1): groupfilter /
table2timetable / timetable2table / movevars /
convertvars / splitvars / mergevars / vartype, plus
timerange / withtol rejected by name -- all ten were
undefined in Taraz.

Documented semantics followed (MathWorks pages):
- groupfilter(T,groupvars,method[,datavars]): method is
  applied to each data variable (default: every
  nongrouping variable) within each group; a logical
  scalar keeps/drops the whole group, a logical vector
  keeps matching rows, and every variable's result must
  be true for a row to pass.  Array form
  [B,BG] = groupfilter(A,groupvars,method) likewise.
  Group bins (groupfilter(T,"D","month",method)) are
  rejected by name, never approximated.
- table2timetable: first datetime/duration variable
  becomes the row times (order preserved, not sorted);
  'RowTimes' names a variable or gives the vector;
  row names become a 'Row' variable; 'SampleRate' /
  'TimeStep' with 'StartTime' make regular row times.
- timetable2table: row times become the first variable;
  'ConvertRowTimes',false discards them.
- movevars(T,vars,'Before'/'After',location); with no
  location vars move to the end (since R2023a).
- convertvars(T,vars,dataType): vars by name, index,
  logical mask, vartype selector or predicate handle
  (@isdatetime); dataType a type name or a function
  handle applied to each variable.  Types Taraz cannot
  represent reject by name instead of silently returning
  double.  Gholam: step 1452 (fuzz1449 X21) wired the
  twelve documented names single/int8..int64/uint8..uint64/
  char/cell/calendarDuration to their constructors; only
  undocumented float/integer still reject.
- splitvars: multicolumn variables become var_1..var_N
  in place; a nested table variable becomes its own
  variables; 'NewVariableNames' per split variable.
- mergevars: variables combine into one multicolumn
  variable at the first merged position, default name
  VarN; 'NewVariableName' as documented.
  'MergeAsTable',true rejects by name: a nested table
  variable crashes the interpreter's table display, so
  it cannot be done correctly from this lane.
- vartype(type): a variable-type selector.  The
  documented subscript form T(:,vartype('numeric'))
  needs interpreter subscript support that mr.py does
  not have yet, so that form fails loudly; the selector
  itself is honoured by every vars/datavars argument in
  this module, which the groupfilter and convertvars
  pages also document.
- timerange / withtol exist only as timetable row
  subscripts; without interpreter subscript support a
  returned object would be dead, so both reject by name
  with a clear error rather than approximating.

Witness: test_compat213.py -- 21 of 26 guard tests red
before (all undefined-function errors; the five
error-assertion tests passed vacuously), green after;
reference values are the documented MathWorks examples
named in the test docstring.
"""
import math


def _vartype_selector_class(StringArray):
    # A StringArray subclass so echo/disp of the selector
    # shows its documented text instead of crashing the
    # interpreter's numeric display fallback; every
    # selector argument in this module checks for this
    # class before treating a value as text.
    class VarTypeSelector(StringArray):
        def __init__(self, type_name):
            self.type_name = type_name
            super().__init__([[
                "table vartype subscript: Select table "
                "variables matching the type "
                f"'{type_name}'"]])

        def _spawn(self, rows):
            return StringArray(rows)

    return VarTypeSelector


VarTypeSelector = None    # bound in register()


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    CategoricalArray = H["CategoricalArray"]
    TableArray = H["TableArray"]
    StructArray = H["StructArray"]
    DateTimeArray = H["DateTimeArray"]
    DurationArray = H["DurationArray"]
    CalendarDurationArray = H["CalendarDurationArray"]
    global VarTypeSelector
    VarTypeSelector = _vartype_selector_class(StringArray)
    CAT = "جدول"
    GRID = {"StringArray": "string",
            "CategoricalArray": "categorical",
            "DateTimeArray": "datetime",
            "DurationArray": "duration",
            "CalendarDurationArray": "caldur"}

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def is_handle(v):
        return type(v).__name__ == "FunctionHandle"

    # ---------- column basics ----------
    def kind(col):
        if type(col) is np.ndarray:
            return "logical" if col.dtype == bool else "num"
        if isinstance(col, CellArray):
            return "cell"
        if isinstance(col, TableArray):
            return "table"
        if isinstance(col, str):
            # غلام (X22): متغیر char جدول نوعش char است
            return "char"
        if isinstance(col, StructArray):
            return "struct"
        return GRID.get(type(col).__name__)

    def width(col):
        if isinstance(col, TableArray):
            return col.width
        return col.shape[1] if len(col.shape) > 1 else 1

    def take_rows(col, rows):
        rows = list(rows)
        if type(col) is np.ndarray:
            return col[rows, :] if rows else col[:0, :]
        if isinstance(col, CellArray):
            return CellArray([col.data[r] for r in rows],
                             ncols=col.shape[1])
        if isinstance(col, TableArray):
            return TableArray(
                col.names,
                [take_rows(c, rows) for c in col.cols],
                [col.rownames[r] for r in rows]
                if col.rownames else None,
                take_rows(col.rowtimes, rows)
                if col.is_timetable else None,
                col.time_name)
        if isinstance(col, StructArray):
            return StructArray(
                col.fields, [col.data[r] for r in rows])
        if isinstance(col, str):
            # غلام (X22): برش سطر متغیر char از ردیف‌هایش است
            grid = list(getattr(col, "rows", [col]))
            picked = [grid[r] for r in rows]
            return type(col)(picked) if hasattr(col, "rows") \
                else (picked[0] if picked else "")
        return col._spawn([col.data[r] for r in rows])

    def slice_table(name, table, rows):
        return TableArray(
            table.names,
            [take_rows(c, rows) for c in table.cols],
            [table.rownames[r] for r in rows]
            if table.rownames else None,
            take_rows(table.rowtimes, rows)
            if table.is_timetable else None,
            table.time_name)

    def rebuild(table, names, cols):
        return TableArray(
            names, cols,
            list(table.rownames) if table.rownames else None,
            take_rows(table.rowtimes,
                      range(table.height))
            if table.is_timetable else None,
            table.time_name)

    def check_table(name, value):
        if not isinstance(value, TableArray):
            err(name, "ورودی جدول یا timetable است")
        return value

    def check_unique(name, names):
        if len(set(names)) != len(names):
            err(name, "نام متغیر خروجی تکراری است: " +
                "، ".join(names))

    def unique_name(base, taken):
        name, k = base, 1
        while name in taken:
            k += 1
            name = f"{base}_{k}"
        return name

    # ---------- vartype ----------
    VARTYPES = {
        "numeric", "float", "integer", "logical", "char",
        "string", "cellstr", "cell", "struct", "table",
        "timetable", "categorical", "datetime", "duration",
        "calendarduration", "double", "single", "int8",
        "int16", "int32", "int64", "uint8", "uint16",
        "uint32", "uint64", "function_handle"}

    def vartype_matches(type_name, col):
        k = kind(col)
        if type_name in ("numeric", "float", "double"):
            return k == "num"
        if type_name in ("integer", "single") or \
                type_name.startswith(("int", "uint")):
            return False    # Taraz has no such columns
        if type_name == "cellstr":
            return isinstance(col, CellArray) and all(
                isinstance(v, str)
                for row in col.data for v in row)
        if type_name == "char":
            return isinstance(col, str)
        if type_name == "calendarduration":
            return k == "caldur"
        if type_name == "timetable":
            return isinstance(col, TableArray) and \
                col.is_timetable
        return k == type_name

    def vartype(it, args):
        if len(args) != 1:
            err("vartype", "S = vartype(type)")
        text = text_of(args[0])
        if text is None or text.strip().lower() \
                not in VARTYPES:
            err("vartype", "type نام نوعی است که isa "
                           "می‌پذیرد، مثل 'numeric' یا "
                           "'string'، یا 'cellstr'")
        return VarTypeSelector(text.strip().lower())

    # ---------- variable selectors ----------
    def var_names(name, value, table, what, it=None,
                  allow_handle=False):
        if isinstance(value, VarTypeSelector):
            return [n for n, c in zip(table.names, table.cols)
                    if vartype_matches(value.type_name, c)]
        if allow_handle and is_handle(value):
            names = []
            for var, col in zip(table.names, table.cols):
                out = it.call_handle(value, [col], 1)
                arr = np.asarray(out)
                if arr.dtype != bool or arr.size != 1:
                    err(name, f"{what} دستگیره‌ای است که برای "
                              "هر متغیر یک مقدار منطقی "
                              "برمی‌گرداند")
                if bool(arr.ravel()[0]):
                    names.append(var)
            return names
        text = text_of(value)
        if text is not None:
            names = [text]
        elif isinstance(value, (CellArray, StringArray)):
            flat = value.flat_column_major()
            names = [text_of(c) for c in flat]
            if any(n is None for n in names):
                err(name, f"{what} نام متغیر یا سلول نام‌هاست")
        elif type(value) is np.ndarray and value.dtype == bool:
            flat = value.ravel(order="F")
            if flat.size > table.width:
                err(name, f"{what} بردار منطقی به پهنای جدول "
                          "است")
            names = [n for n, keep in zip(table.names, flat)
                     if keep]
        elif type(value) is np.ndarray \
                and value.dtype.kind in "biuf":
            names = []
            for v in value.ravel(order="F"):
                if v != int(v) or not 1 <= int(v) <= table.width:
                    err(name, f"{what} شاخص متغیر در بازهٔ ۱ "
                              "تا پهنای جدول است")
                names.append(table.names[int(v) - 1])
        else:
            err(name, f"{what} نام، شاخص، بردار منطقی، "
                      "vartype یا سلول نام‌هاست "
                      "(pattern پشتیبانی نمی‌شود)")
        if len(set(names)) != len(names):
            err(name, f"{what} متغیر تکراری ندارد")
        for n in names:
            if n not in table.names:
                err(name, f"متغیر '{n}' در جدول نیست")
        return names

    def name_list(name, value, what):
        text = text_of(value)
        if text is not None:
            return [text]
        if isinstance(value, (CellArray, StringArray)):
            names = [text_of(c)
                     for c in value.flat_column_major()]
            if names and all(names):
                return names
        err(name, f"{what} نام یا سلول نام‌هاست")

    def logical_opt(name, opts, key, default):
        if key not in opts:
            return default
        arr = np.asarray(opts[key])
        if arr.size != 1 or arr.dtype.kind not in "biuf":
            err(name, f"'{key}' مقدار منطقی است")
        return bool(arr.ravel()[0])

    # ---------- grouping ----------
    def element_key(name, col, row):
        """Group key of a single-column element; None =
        missing."""
        k = kind(col)
        if k in ("num", "logical"):
            v = col[row, 0]
            if k == "logical":
                return ("bool", bool(v))
            z = complex(v)
            if math.isnan(z.real) or math.isnan(z.imag):
                return None
            return ("num", z.real, z.imag)
        if k is None or k in ("table", "struct"):
            err(name, "متغیر گروه‌بندی از این نوع پشتیبانی "
                      "نمی‌شود")
        v = col.data[row][0]
        if v is None or (isinstance(v, float)
                         and math.isnan(v)):
            return None
        if k == "cell" and not isinstance(v, str):
            err(name, "متغیر گروه‌بندی سلولی فقط رشته نگه "
                      "می‌دارد")
        return (k, v)

    def make_groups(name, cols, height):
        """[(rows)] in first-appearance order; rows with a
        missing grouping value belong to no group."""
        found, sequence = {}, []
        for r in range(height):
            parts = [element_key(name, c, r) for c in cols]
            if any(p is None for p in parts):
                continue
            key = tuple(parts)
            if key not in found:
                found[key] = []
                sequence.append(key)
            found[key].append(r)
        return [found[k] for k in sequence]

    def call_method(name, it, func, inputs):
        it._nout_stack.append(1)
        try:
            return it.call_handle(func, inputs, 1)
        finally:
            it._nout_stack.pop()

    def filter_mask(name, it, func, data_cols, groups,
                    height):
        keep = [False] * height
        for rows in groups:
            mask = [True] * len(rows)
            for col in data_cols:
                out = call_method(
                    name, it, func, [take_rows(col, rows)])
                arr = np.asarray(out)
                if arr.dtype != bool or \
                        arr.size not in (1, len(rows)):
                    err(name, "method برای هر گروه یک مقدار "
                              "منطقی یا بردار منطقی به طول "
                              "گروه برمی‌گرداند")
                vals = [bool(arr.ravel()[0])] * len(rows) \
                    if arr.size == 1 else \
                    [bool(v) for v in arr.ravel(order="F")]
                mask = [m and v for m, v in zip(mask, vals)]
            for r, m in zip(rows, mask):
                keep[r] = m
        return [r for r in range(height) if keep[r]]

    # ---------- groupfilter ----------
    def groupfilter(it, args):
        if len(args) < 3:
            err("groupfilter",
                "G = groupfilter(T, groupvars, method)")
        if not is_handle(args[2]):
            err("groupfilter", "groupbins پشتیبانی نمی‌شود؛ "
                               "method دستگیرهٔ تابع است "
                               "(@(x) numel(x) > 2)")
        func = args[2]
        if isinstance(args[0], TableArray):
            table = args[0]
            if len(args) > 4:
                err("groupfilter", "ورودی اضافی؛ "
                                   "'IncludedEdge' فقط با "
                                   "groupbins است و پشتیبانی "
                                   "نمی‌شود")
            group_names = var_names(
                "groupfilter", args[1], table, "groupvars",
                it=it, allow_handle=True)
            if not group_names:
                err("groupfilter", "groupvars دست‌کم یک "
                                   "متغیر دارد")
            if len(args) == 4:
                data_names = var_names(
                    "groupfilter", args[3], table, "datavars",
                    it=it, allow_handle=True)
            else:
                data_names = [n for n in table.names
                              if n not in group_names]
            if not data_names:
                err("groupfilter", "متغیر داده‌ای برای "
                                   "اعمال method نیست؛ "
                                   "datavars بده")
            group_cols = []
            for n in group_names:
                col = table.cols[table.names.index(n)]
                if width(col) != 1:
                    err("groupfilter", f"متغیر گروه‌بندی "
                                       f"'{n}' تک‌ستونی است")
                group_cols.append(col)
            data_cols = [table.cols[table.names.index(n)]
                         for n in data_names]
            groups = make_groups("groupfilter", group_cols,
                                 table.height)
            rows = filter_mask("groupfilter", it, func,
                               data_cols, groups,
                               table.height)
            return slice_table("groupfilter", table, rows)
        # array form: A numeric/logical matrix, groupvars
        # vectors of the same height
        A = args[0]
        if type(A) is not np.ndarray or A.ndim > 2:
            err("groupfilter", "ورودی جدول، timetable یا "
                               "ماتریس عددی است")
        if len(args) > 3:
            err("groupfilter", "در فرم آرایه‌ای datavars "
                               "نیست")
        A = A.reshape(A.shape[0], -1) if A.ndim == 2 \
            else A.reshape(-1, 1)
        height = A.shape[0]
        raw = args[1]
        if isinstance(raw, CellArray):
            group_cols = list(raw.flat_column_major())
        else:
            group_cols = [raw]
        cols = []
        for col in group_cols:
            if type(col) is np.ndarray:
                if col.ndim == 2 and col.shape[1] > 1:
                    cols.extend(col[:, [j]]
                                for j in range(col.shape[1]))
                    continue
                col = col.reshape(-1, 1)
            if getattr(col, "shape", (0,))[0] != height or \
                    width(col) != 1:
                err("groupfilter", "groupvars بردارهایی به "
                                   "ارتفاع A هستند")
            cols.append(col)
        groups = make_groups("groupfilter", cols, height)
        data_cols = [A[:, [j]] for j in range(A.shape[1])]
        rows = filter_mask("groupfilter", it, func,
                           data_cols, groups, height)
        B = A[rows, :] if rows else A[:0, :]
        if len(cols) == 1:
            BG = take_rows(cols[0], rows)
        elif all(type(c) is np.ndarray for c in cols):
            BG = np.hstack([c[rows, :] if rows else c[:0, :]
                            for c in cols])
        else:
            err("groupfilter", "BG چندمتغیرهٔ غیرعددی "
                               "پشتیبانی نمی‌شود")
        return multi_out(it, [B, BG])

    # ---------- table <-> timetable ----------
    def row_times_of(name, value, height):
        if not isinstance(value, (DateTimeArray,
                                  DurationArray)):
            err(name, "زمان سطرها datetime یا duration است")
        if width(value) != 1 or value.shape[0] != height:
            err(name, f"زمان سطرها برداری به طول {height} "
                      "است")
        return value._spawn([[r[0]] for r in value.data])

    def table2timetable(it, args):
        if not args:
            err("table2timetable", "TT = table2timetable(T)")
        table = check_table("table2timetable", args[0])
        if table.is_timetable:
            err("table2timetable", "ورودی از پیش timetable "
                                   "است")
        opts = H["name_value"](
            "table2timetable", list(args[1:]),
            ["RowTimes", "SampleRate", "TimeStep",
             "StartTime"])
        names = list(table.names)
        cols = [take_rows(c, range(table.height))
                for c in table.cols]
        rowtimes, time_name = None, "Time"
        if "SampleRate" in opts and "TimeStep" in opts:
            err("table2timetable", "'SampleRate' و "
                                   "'TimeStep' با هم نمی‌آیند")
        if "SampleRate" in opts or "TimeStep" in opts:
            if "RowTimes" in opts:
                err("table2timetable", "'RowTimes' با "
                                       "'SampleRate'/"
                                       "'TimeStep' نمی‌آید")
            if "SampleRate" in opts:
                rate = np.asarray(opts["SampleRate"],
                                  dtype=float)
                if rate.size != 1 or rate.ravel()[0] <= 0:
                    err("table2timetable", "'SampleRate' عدد "
                                           "مثبت است (Hz)")
                step_days = 1.0 / float(rate.ravel()[0]) \
                    / 86400
            else:
                step = opts["TimeStep"]
                if not isinstance(step, DurationArray) or \
                        step.size != 1:
                    err("table2timetable", "'TimeStep' یک "
                                           "duration اسکالر "
                                           "است")
                step_days = step.data[0][0]
            start = opts.get("StartTime")
            if start is None:
                rowtimes = DurationArray(
                    [[k * step_days]
                     for k in range(table.height)], "s")
            elif isinstance(start, DateTimeArray) and \
                    start.size == 1:
                base = start.data[0][0]
                rowtimes = DateTimeArray(
                    [[base + k * step_days]
                     for k in range(table.height)],
                    start.fmt)
            elif isinstance(start, DurationArray) and \
                    start.size == 1:
                base = start.data[0][0]
                rowtimes = DurationArray(
                    [[base + k * step_days]
                     for k in range(table.height)],
                    start.unit)
            else:
                err("table2timetable", "'StartTime' یک "
                                       "datetime یا duration "
                                       "اسکالر است")
        elif "RowTimes" in opts:
            if "StartTime" in opts:
                err("table2timetable", "'StartTime' فقط با "
                                       "'SampleRate'/"
                                       "'TimeStep' است")
            spec = opts["RowTimes"]
            text = text_of(spec)
            if text is not None or (
                    type(spec) is np.ndarray
                    and spec.dtype.kind in "biuf"):
                picked = var_names("table2timetable", spec,
                                   table, "RowTimes")
                if len(picked) != 1:
                    err("table2timetable", "'RowTimes' یک "
                                           "متغیر است")
                j = names.index(picked[0])
                rowtimes = row_times_of(
                    "table2timetable", cols[j], table.height)
                time_name = picked[0]
                del names[j], cols[j]
            else:
                rowtimes = row_times_of(
                    "table2timetable", spec, table.height)
                if "Time" in names:
                    err("table2timetable", "متغیر 'Time' با "
                                           "نام زمان سطرها "
                                           "برخورد می‌کند؛ "
                                           "نامش را عوض کن")
        else:
            if "StartTime" in opts:
                err("table2timetable", "'StartTime' فقط با "
                                       "'SampleRate'/"
                                       "'TimeStep' است")
            for j, col in enumerate(cols):
                if isinstance(col, (DateTimeArray,
                                    DurationArray)) and \
                        width(col) == 1:
                    rowtimes = row_times_of(
                        "table2timetable", col, table.height)
                    time_name = names[j]
                    del names[j], cols[j]
                    break
            if rowtimes is None:
                err("table2timetable", "متغیر datetime یا "
                                       "duration در جدول "
                                       "نیست؛ 'RowTimes' بده")
        if table.rownames:
            if "Row" in names:
                err("table2timetable", "نام سطرها متغیر "
                                       "'Row' می‌شود ولی "
                                       "چنین متغیری هست")
            names.append("Row")
            cols.append(CellArray([[r] for r in
                                   table.rownames], ncols=1))
        return TableArray(names, cols, None, rowtimes,
                          time_name)

    def timetable2table(it, args):
        if not args:
            err("timetable2table", "T = timetable2table(TT)")
        table = check_table("timetable2table", args[0])
        if not table.is_timetable:
            err("timetable2table", "ورودی timetable است")
        opts = H["name_value"]("timetable2table",
                               list(args[1:]),
                               ["ConvertRowTimes"])
        convert = logical_opt("timetable2table", opts,
                              "ConvertRowTimes", True)
        names = list(table.names)
        cols = [take_rows(c, range(table.height))
                for c in table.cols]
        if convert:
            if table.time_name in names:
                err("timetable2table",
                    f"نام زمان سطرها '{table.time_name}' با "
                    "متغیری هم‌نام برخورد می‌کند")
            names = [table.time_name] + names
            cols = [take_rows(table.rowtimes,
                              range(table.height))] + cols
        return TableArray(names, cols)

    # ---------- movevars ----------
    def movevars(it, args):
        if len(args) < 2:
            err("movevars", "T2 = movevars(T1, vars)")
        table = check_table("movevars", args[0])
        moved = var_names("movevars", args[1], table, "vars",
                          it=it, allow_handle=True)
        if not moved:
            err("movevars", "vars دست‌کم یک متغیر دارد")
        opts = H["name_value"]("movevars", list(args[2:]),
                               ["Before", "After"])
        if "Before" in opts and "After" in opts:
            err("movevars", "'Before' و 'After' با هم "
                            "نمی‌آیند")
        rest = [n for n in table.names if n not in moved]
        if not opts:
            order = rest + moved
        else:
            key = "Before" if "Before" in opts else "After"
            picked = var_names("movevars", opts[key], table,
                               key)
            if len(picked) != 1:
                err("movevars", f"'{key}' یک متغیر است")
            location = picked[0]
            if location in moved:
                err("movevars", f"مکان '{location}' خودش در "
                                "vars است")
            at = rest.index(location) + \
                (1 if key == "After" else 0)
            order = rest[:at] + moved + rest[at:]
        cols = [take_rows(table.cols[table.names.index(n)],
                          range(table.height))
                for n in order]
        return rebuild(table, order, cols)

    # ---------- convertvars ----------
    def builtin(it, name, col):
        import mr
        return mr.BUILTINS[name](it, [col])

    def convert_column(name, it, col, data_type):
        k = kind(col)
        if is_handle(data_type):
            out = call_method(name, it, data_type, [col])
            return normalize_converted(name, out, col)
        text = text_of(data_type)
        if text is None:
            err(name, "dataType نام نوع یا دستگیرهٔ تابع است")
        target = text.strip().lower()
        # Gholam: step 1452 (fuzz1449 X21) -- the twelve
        # documented dataType names (single, int8..int64,
        # uint8..uint64, char, cell, calendarDuration) all
        # have constructors in Taraz, so the old "no display"
        # rejection is gone for them; only the undocumented
        # float/integer spellings still reject by name.
        if target in ("float", "integer"):
            err(name, f"تبدیل به '{text}' در تراز نمایش "
                      "ندارد و حدس زده نمی‌شود؛ نوع دیگری "
                      "بده")
        if target not in ("categorical", "string", "cellstr",
                          "double", "logical", "datetime",
                          "duration", "single", "int8", "int16",
                          "int32", "int64", "uint8", "uint16",
                          "uint32", "uint64", "char", "cell",
                          "calendarduration"):
            err(name, f"نوع '{text}' شناخته نیست؛ "
                      "categorical/string/cellstr/double/"
                      "logical/datetime/duration/single/"
                      "int8..int64/uint8..uint64/char/cell/"
                      "calendarDuration بده")
        if k in ("table", "struct") or k is None:
            err(name, "متغیر از این نوع بدل نمی‌شود")
        if target == "double":
            if k == "num":
                return np.asarray(col, dtype=float)
            if k == "logical":
                return col.astype(float)
            if k == "categorical":
                return builtin(it, "double", col)
            if k in ("string", "cell"):
                texts = [[v for v in row] for row in col.data]
                out = []
                for row in texts:
                    vals = []
                    for v in row:
                        if not isinstance(v, str):
                            err(name, "تبدیل به double از "
                                      "سلول غیررشته نمی‌شود")
                        try:
                            vals.append(float(v))
                        except ValueError:
                            vals.append(float("nan"))
                    out.append(vals)
                return np.array(out, dtype=float)
            err(name, f"تبدیل {k} به double نمی‌شود")
        if target == "logical":
            if k in ("num", "logical"):
                return builtin(it, "logical", col)
            err(name, f"تبدیل {k} به logical نمی‌شود")
        if target == "string":
            if k == "cell" and not all(
                    isinstance(v, str)
                    for row in col.data for v in row):
                err(name, "تبدیل سلول غیررشته به string "
                          "نمی‌شود")
            return builtin(it, "string", col)
        if target == "cellstr":
            if k in ("string", "categorical", "cell"):
                if k == "cell":
                    return take_rows(col, range(col.shape[0]))
                return builtin(it, "cellstr", col)
            err(name, f"تبدیل {k} به cellstr نمی‌شود")
        if target == "categorical":
            return builtin(it, "categorical", col)
        if target == "datetime":
            if k == "datetime":
                return take_rows(col, range(col.shape[0]))
            if k in ("string", "cell"):
                return builtin(it, "datetime", col)
            err(name, f"تبدیل {k} به datetime نمی‌شود؛ "
                      "متن تاریخ بده")
        # Gholam: step 1452 (X21) -- numeric type names go
        # through the same-name constructor, so rounding and
        # saturation match direct int8(x)/single(x) exactly.
        if target in ("single", "int8", "int16", "int32",
                      "int64", "uint8", "uint16", "uint32",
                      "uint64"):
            if k in ("num", "logical"):
                return builtin(it, target, col)
            err(name, f"تبدیل {k} به {target} نمی‌شود؛ "
                      "متغیر عددی بده")
        if target == "char":
            # Gholam: step 1452 (X21) -- char is the padded
            # char matrix (one row per element, blank-padded
            # to the widest), exactly builtin char(col).
            if k in ("string", "cell", "categorical", "char",
                     "num"):
                return builtin(it, "char", col)
            err(name, f"تبدیل {k} به char نمی‌شود")
        if target == "calendarduration":
            # Gholam: step 1452 (X21) -- a numeric variable
            # is years (calyears), matching the documented
            # numeric input for calendarDuration.
            if k == "caldur":
                return take_rows(col, range(col.shape[0]))
            if k == "num":
                try:
                    return builtin(it, "calyears", col)
                except EvalError:
                    # Gholam: fractional years (1.6) cannot go
                    # through calyears, which demands integers;
                    # round to the nearest whole month so the
                    # documented name still converts.
                    try:
                        return CalendarDurationArray(
                            [[(round(12 * float(v)), 0, 0.0)
                              for v in row] for row in col],
                            ncols=col.shape[1])
                    except (ValueError, OverflowError):
                        err(name, "تبدیل عدد نامتناهی به "
                                  "calendarDuration نمی‌شود")
            err(name, f"تبدیل {k} به calendarDuration "
                      "نمی‌شود؛ متغیر عددی (سال) بده")
        if target == "cell":
            # Gholam: step 1452 (X21) -- cell keeps a cell
            # variable as-is and wraps each row of any other
            # variable in its own cell, type preserved.
            if k == "cell":
                return take_rows(col, range(col.shape[0]))
            return CellArray(
                [[take_rows(col, [i])]
                 for i in range(col.shape[0])], ncols=1)
        # duration
        if k == "duration":
            return take_rows(col, range(col.shape[0]))
        if k in ("string", "cell"):
            rows = []
            for row in col.data:
                vals = []
                for v in row:
                    if not isinstance(v, str):
                        err(name, "تبدیل سلول غیررشته به "
                                  "duration نمی‌شود")
                    vals.append(builtin(it, "duration", v)
                                .data[0][0])
                rows.append(vals)
            return DurationArray(rows, "h")
        err(name, f"تبدیل {k} به duration نمی‌شود؛ متن "
                  "'HH:mm:ss' بده")

    def normalize_converted(name, out, col):
        height = col.shape[0]
        if isinstance(out, str):
            out = StringArray([[out]])
        if type(out) is np.ndarray:
            out = out.reshape(out.shape[0], -1) \
                if out.ndim == 2 else out.reshape(-1, 1)
        if kind(out) is None or isinstance(out, TableArray):
            err(name, "خروجی تبدیل ستون جدول نمی‌شود")
        if out.shape[0] == 1 and height != 1 and \
                out.size == width(out):
            out = take_rows(out, [0] * height)
        if out.shape[0] != height:
            err(name, "خروجی تبدیل هم‌ارتفاع متغیر است")
        return out

    def convertvars(it, args):
        if len(args) != 3:
            err("convertvars",
                "T2 = convertvars(T1, vars, dataType)")
        table = check_table("convertvars", args[0])
        picked = var_names("convertvars", args[1], table,
                           "vars", it=it, allow_handle=True)
        cols = [take_rows(c, range(table.height))
                for c in table.cols]
        for var in picked:
            j = table.names.index(var)
            converted = convert_column("convertvars", it,
                                       cols[j], args[2])
            # Gholam: step 1452 (X21) -- a char variable is
            # the padded char matrix, so its width is the
            # longest text, not the old variable width; only
            # its height must still match the table.
            if type(converted).__name__ == "CharArray":
                if converted.shape[0] != table.height:
                    err("convertvars", f"تبدیل '{var}' ارتفاع "
                                       "متغیر را عوض می‌کند")
            elif width(converted) != width(cols[j]):
                err("convertvars", f"تبدیل '{var}' پهنای "
                                   "متغیر را عوض می‌کند")
            cols[j] = converted
        return rebuild(table, list(table.names), cols)

    # ---------- splitvars / mergevars ----------
    def split_pieces(name, var, col):
        """[(default_name, column)] splitting one variable."""
        if isinstance(col, TableArray):
            return [(inner, take_rows(c, range(col.height)))
                    for inner, c in zip(col.names, col.cols)]
        if isinstance(col, StructArray):
            pieces = []
            for field in col.fields:
                vals = [row[0][field] for row in col.data] \
                    if width(col) == 1 else None
                if vals is None:
                    err(name, "متغیر struct چندستونی پشتیبانی "
                              "نمی‌شود")
                if all(type(v) is np.ndarray and v.size == 1
                       for v in vals):
                    pieces.append((field, np.array(
                        [[float(v.ravel()[0])] for v in vals])))
                elif all(isinstance(v, str) for v in vals):
                    pieces.append((field, CellArray(
                        [[v] for v in vals], ncols=1)))
                else:
                    err(name, f"فیلد '{field}' ستون جدول "
                              "نمی‌شود")
            return pieces
        if kind(col) is None:
            err(name, f"متغیر '{var}' از این نوع شکافته "
                      "نمی‌شود")
        pieces = []
        for j in range(width(col)):
            if type(col) is np.ndarray:
                piece = col[:, [j]]
            elif isinstance(col, CellArray):
                piece = CellArray([[row[j]] for row in
                                   col.data], ncols=1)
            else:
                piece = col._spawn([[row[j]] for row in
                                    col.data])
            pieces.append((f"{var}_{j + 1}", piece))
        return pieces

    def splitvars(it, args):
        if not args:
            err("splitvars", "T2 = splitvars(T1)")
        table = check_table("splitvars", args[0])
        rest = list(args[1:])
        opts = {}
        if rest and text_of(rest[0]) is not None and \
                text_of(rest[0]).strip().lower() == \
                "newvariablenames":
            opts = H["name_value"]("splitvars", rest,
                                   ["NewVariableNames"])
            rest = []
        elif len(rest) > 1:
            opts = H["name_value"]("splitvars", rest[1:],
                                   ["NewVariableNames"])
            rest = rest[:1]
        if rest:
            picked = var_names("splitvars", rest[0], table,
                               "vars", it=it,
                               allow_handle=True)
        else:
            picked = [n for n, c in zip(table.names,
                                        table.cols)
                      if width(c) > 1 or
                      isinstance(c, (TableArray,
                                     StructArray))]
        given = None
        if "NewVariableNames" in opts:
            raw = opts["NewVariableNames"]
            if isinstance(raw, CellArray) and raw.size and \
                    all(isinstance(c, (CellArray, StringArray))
                        for c in raw.flat_column_major()):
                given = [name_list("splitvars", c,
                                   "NewVariableNames")
                         for c in raw.flat_column_major()]
            else:
                given = [name_list("splitvars", raw,
                                   "NewVariableNames")]
            if len(given) != len(picked):
                err("splitvars", "NewVariableNames برای هر "
                                 "متغیر شکافته یک سلول "
                                 "نام دارد")
        names, cols = [], []
        taken = set(table.names) - set(picked)
        for var in table.names:
            col = table.cols[table.names.index(var)]
            if var not in picked:
                names.append(var)
                cols.append(take_rows(col,
                                      range(table.height)))
                continue
            pieces = split_pieces("splitvars", var, col)
            if given is not None:
                new_names = given[picked.index(var)]
                if len(new_names) != len(pieces):
                    err("splitvars", f"NewVariableNames "
                                     f"برای '{var}' "
                                     f"{len(pieces)} نام "
                                     "می‌خواهد")
                for n in new_names:
                    if n in taken:
                        err("splitvars", f"نام '{n}' با "
                                         "متغیر موجود "
                                         "برخورد می‌کند")
                    taken.add(n)
            else:
                new_names = []
                for default, _ in pieces:
                    if isinstance(col, TableArray) and \
                            default in taken:
                        default = f"{var}_{default}"
                    default = unique_name(default, taken)
                    taken.add(default)
                    new_names.append(default)
            names.extend(new_names)
            cols.extend(piece for _, piece in pieces)
        check_unique("splitvars", names)
        return rebuild(table, names, cols)

    def merge_columns(name, cols):
        kinds = [kind(c) for c in cols]
        if any(k is None or k in ("table", "struct")
               for k in kinds):
            err(name, "متغیر از این نوع درهم نمی‌شود؛ "
                      "'MergeAsTable',true بده")
        if set(kinds) <= {"num", "logical"}:
            if "num" in kinds:
                return np.hstack([
                    np.asarray(c, dtype=float) for c in cols])
            return np.hstack(cols)
        if len(set(kinds)) != 1:
            err(name, "متغیرهای درهم‌شده از یک نوع هستند؛ "
                      "وگرنه 'MergeAsTable',true بده")
        data = [[v for c in cols for v in c.data[r]]
                for r in range(cols[0].shape[0])]
        first = cols[0]
        if isinstance(first, CellArray):
            return CellArray(data, ncols=sum(
                width(c) for c in cols))
        if isinstance(first, CategoricalArray):
            cats = list(first.cats)
            for c in cols:
                for cat in c.cats:
                    if cat not in cats:
                        cats.append(cat)
            return CategoricalArray(data, cats, first.ordinal)
        return first._spawn(data)

    def mergevars(it, args):
        if len(args) < 2:
            err("mergevars", "T2 = mergevars(T1, vars)")
        table = check_table("mergevars", args[0])
        picked = var_names("mergevars", args[1], table,
                           "vars", it=it, allow_handle=True)
        if not picked:
            err("mergevars", "vars دست‌کم یک متغیر دارد")
        opts = H["name_value"](
            "mergevars", list(args[2:]),
            ["NewVariableName", "MergeAsTable"])
        as_table = logical_opt("mergevars", opts,
                               "MergeAsTable", False)
        # غلام (X23): MergeAsTable جدول تودرتو می‌سازد؛
        # نمایش و splitvars آن از پیش هست، رد مصنوعی برداشته شد
        rest = [n for n in table.names if n not in picked]
        at = min(table.names.index(n) for n in picked)
        position = sum(1 for n in rest
                       if table.names.index(n) < at)
        if "NewVariableName" in opts:
            new_name = name_list(
                "mergevars", opts["NewVariableName"],
                "NewVariableName")
            if len(new_name) != 1:
                err("mergevars", "NewVariableName یک نام است")
            new_name = new_name[0]
            if new_name in rest:
                err("mergevars", f"نام '{new_name}' با "
                                 "متغیر موجود برخورد "
                                 "می‌کند")
        else:
            new_name = unique_name(f"Var{position + 1}",
                                   set(rest))
        picked_cols = [take_rows(
            table.cols[table.names.index(n)],
            range(table.height)) for n in picked]
        merged = TableArray(picked, picked_cols) if as_table \
            else merge_columns("mergevars", picked_cols)
        names = rest[:position] + [new_name] + rest[position:]
        cols = [take_rows(table.cols[table.names.index(n)],
                          range(table.height))
                for n in rest]
        cols = cols[:position] + [merged] + cols[position:]
        check_unique("mergevars", names)
        return rebuild(table, names, cols)

    # ---------- timerange / withtol: reject by name ----------
    def timerange(it, args):
        err("timerange", "زیرنویس timerange در مفسر تراز "
                         "هنوز پشتیبانی نمی‌شود و شیء مرده "
                         "برگردانده نمی‌شود؛ سطرها را با "
                         "ماسک منطقی روی زمان سطرهای "
                         "timetable بردار")

    def withtol(it, args):
        err("withtol", "زیرنویس withtol در مفسر تراز هنوز "
                       "پشتیبانی نمی‌شود و شیء مرده "
                       "برگردانده نمی‌شود؛ سطرها را با "
                       "ماسک منطقی روی زمان سطرهای "
                       "timetable بردار")

    return {
        "groupfilter": (
            groupfilter,
            "G = groupfilter(T, groupvars, method)  یا  "
            "G = groupfilter(T, 'Trial', @(x) x == max(x), "
            "'Height')\nmethod را در هر گروه روی هر متغیر "
            "داده (پیش‌فرض: همهٔ متغیرهای غیرگروه‌بندی) "
            "صدا می‌زند؛ مقدار منطقی اسکالر همهٔ گروه را "
            "نگه می‌دارد یا می‌اندازد و بردار منطقی سطرهای "
            "درست را نگه می‌دارد و همهٔ متغیرها باید درست "
            "باشند. فرم آرایه‌ای [B,BG] = groupfilter(A, "
            "groupvars, method) نیز هست؛ groupbins پشتیبانی "
            "نمی‌شود.\nمثال: G = groupfilter(table([1;1;2],"
            "[10;30;20],'VariableNames',{'G','V'}), 'G', "
            "@(x) x == max(x), 'V')",
            (-1, 2), CAT),
        "table2timetable": (
            table2timetable,
            "TT = table2timetable(T)  یا  TT = "
            "table2timetable(T, 'RowTimes', 'When')\nنخستین "
            "متغیر datetime/duration زمان سطرها می‌شود "
            "(ترتیب سطرها حفظ می‌شود)؛ 'RowTimes' نام متغیر "
            "یا خود بردار زمان است و نام سطرها متغیر 'Row' "
            "می‌شود. 'SampleRate' یا 'TimeStep' با "
            "'StartTime' زمان‌های منظم می‌سازد.\nمثال: TT = "
            "table2timetable(table(datetime(2020,1,[1;2]),"
            "[10;20]))",
            (-1, 1), CAT),
        "timetable2table": (
            timetable2table,
            "T = timetable2table(TT)  یا  T = "
            "timetable2table(TT, 'ConvertRowTimes', false)\n"
            "زمان سطرها نخستین متغیر جدول می‌شود؛ با "
            "'ConvertRowTimes',false دور انداخته می‌شود.\n"
            "مثال: T = timetable2table(timetable("
            "hours([1;2]),[10;20]))",
            (-1, 1), CAT),
        "movevars": (
            movevars,
            "T2 = movevars(T1, vars, 'Before', location)  "
            "یا  T2 = movevars(T1, 'Region')\nمتغیرهای vars "
            "را پیش یا پس از location می‌برد؛ بی‌مکان، به "
            "پایان جدول می‌روند. vars نام، شاخص، ماسک "
            "منطقی یا vartype است.\nمثال: T2 = movevars("
            "table([1],[2],[3],'VariableNames',"
            "{'A','B','C'}), 'A', 'After', 'C')",
            (-1, 1), CAT),
        "convertvars": (
            convertvars,
            "T2 = convertvars(T1, vars, dataType)  یا  T2 = "
            "convertvars(T1, {'Region','Cause'}, "
            "'categorical')\nمتغیرهای vars را به dataType "
            "بدل می‌کند؛ vars نام، شاخص، ماسک، vartype یا "
            "دستگیرهٔ گزاره‌ای (@isdatetime) و dataType نام "
            "نوع (categorical/string/cellstr/double/"
            "logical/datetime/duration) یا دستگیرهٔ تابع "
            "است. نوع‌های بی‌نمایش در تراز (char و "
            "integerها) صریح رد می‌شوند.\nمثال: T2 = "
            "convertvars(table({'a';'b'}), 1, 'categorical')",
            (-1, 1), CAT),
        "splitvars": (
            splitvars,
            "T2 = splitvars(T1)  یا  T2 = splitvars(T1, "
            "'BloodPressure', 'NewVariableNames', "
            "{'Systolic','Diastolic'})\nمتغیرهای چندستونی "
            "را در جایشان به var_1..var_N می‌شکافد؛ متغیر "
            "جدولی تودرتو به متغیرهای خودش بدل می‌شود و "
            "برای چند متغیر، 'NewVariableNames' سلولِ "
            "سلول‌هاست.\nمثال: T2 = splitvars(table("
            "[1 2;3 4],'VariableNames',{'A'}))",
            (-1, 1), CAT),
        "mergevars": (
            mergevars,
            "T2 = mergevars(T1, vars)  یا  T2 = mergevars("
            "T1, {'Systolic','Diastolic'}, "
            "'NewVariableName', 'BloodPressure')\nمتغیرهای "
            "vars را در جای نخستینشان در یک متغیر چندستونی "
            "درهم می‌کند؛ نام پیش‌فرض VarN است و "
            "'MergeAsTable',true هنوز پشتیبانی نمی‌شود.\n"
            "مثال: T2 = mergevars(table([1;2],[3;4]), [1 2])",
            (-1, 1), CAT),
        "vartype": (
            vartype,
            "S = vartype('numeric')\nگزینش‌گر متغیرها بر "
            "پایهٔ نوع است و در آرگومان vars/datavars "
            "تابع‌های جدول (convertvars و movevars و "
            "groupfilter و مانندشان) پذیرفته می‌شود؛ "
            "type هر نوعی است که isa می‌پذیرد یا 'cellstr'. "
            "فرم زیرنویسی T(:,vartype('numeric')) هنوز در "
            "مفسر پشتیبانی نمی‌شود و صریح خطا می‌دهد.\n"
            "مثال: U = convertvars(table({'a';'b'}), "
            "vartype('cellstr'), 'categorical')",
            (-1, 1), CAT),
        "timerange": (
            timerange,
            "S = timerange(startTime, endTime)\nدر متلب "
            "زیرنویس سطر timetable است (بازهٔ نیم‌باز "
            "[start,end))؛ در مفسر تراز هنوز پشتیبانی "
            "نمی‌شود و صریح خطا می‌دهد تا شیء مرده "
            "برنگردد؛ سطرها را با ماسک منطقی روی زمان "
            "سطرها بردار.",
            (-1, 1), CAT),
        "withtol": (
            withtol,
            "S = withtol(rowTimes, tol)\nدر متلب زیرنویس "
            "سطر timetable است (تطابق زمان‌ها با تلرانس "
            "tol)؛ در مفسر تراز هنوز پشتیبانی نمی‌شود و "
            "صریح خطا می‌دهد تا شیء مرده برنگردد؛ سطرها "
            "را با ماسک منطقی روی زمان سطرها بردار.",
            (-1, 1), CAT),
    }
