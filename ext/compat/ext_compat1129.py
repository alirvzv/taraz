# -*- coding: utf-8 -*-
"""گام ۱۱۲۹ — خانوادهٔ جدول و تایم‌تیبل: بستن رده‌های D01 تا
D12 فازینگ ۱۱۲۶ (لاین ۱ سازگاری، ۲۰۲۶-۱۲-۳۰). شاهد پیش از
اصلاح، همان اسکریپت fuzz/fuzz1126.py با بذر 11261126 روی همین
ماشین: ۶٬۳۵۳ مورد، ۶۳٬۴۲۲ عنصر، ۶۳۰ ناهمخوانی در ۱۲ رده.
اصلاح‌ها رهگیری Interpreter.call_named و eval_call و
exec_lassign در همین فایل‌اند (الگوی ext_compat1124؛ این ماژول
در ترتیب الفبایی پیش از مالکان بعدی جدول می‌نشیند و صورت‌های
ناشناخته را به زنجیرهٔ زیر خود می‌سپارد)؛ D03 و D11 و D12 در
هستهٔ mr.py بسته شدند (exec_cassign و _readtable_builtin).

بسته‌شده: D01 صورت جدولی pivot با Rows و Columns و
DataVariable و Method؛ D02 groupsummary و groupcounts روی
timetable؛ D04 گزینشگر vartype در datavars و InputVariables و
GroupingVariables؛ D05 گزینهٔ FillValues در outerjoin؛ D06 کلید
نام سطر در innerjoin و outerjoin وقتی متغیر هم‌نام نیست؛ D07
رشد جدول تهی با T.A و addvars و خروجی صفرسطری groupsummary و
groupcounts روی جدول صفرسطری؛ D08 نام پیش‌فرض array2table از
نام آرایهٔ ورودی؛ D09 مبنای commonrange در synchronize؛ D10
روش none و گزینهٔ EndValues در retime.
محدودیت‌های صادقانه در notes/compat/compat1129-fa.md ثبت‌اند.
وابستگی تازه جز numpy و scipy نیست؛ pandas فقط اوراکل تست است.
"""
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    StructArray = H["StructArray"]
    TableArray = H["TableArray"]
    CategoricalArray = H["CategoricalArray"]
    DateTimeArray = H["DateTimeArray"]
    DurationArray = H["DurationArray"]
    CalendarDurationArray = H["CalendarDurationArray"]

    import mr as _mr

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def outs(requested, values):
        if requested <= 1:
            return values[0]
        return _mr.MultiOut(values[:requested])

    def is_selector(v):
        return type(v).__name__ == "VarTypeSelector" \
            and hasattr(v, "type_name")

    def truthy(v):
        if isinstance(v, bool):
            return v
        if type(v) is np.ndarray and v.size == 1:
            return bool(v.ravel()[0])
        return bool(v)

    def text_items(v):
        return _mr._text_items(v)

    def var_names_of(t, spec, what="vars"):
        """Variable names from a vars/datavars spec (name,
        cellstr, indices, logical mask, vartype selector), or
        None when the form is not confidently parseable here."""
        if is_selector(spec):
            idx = _mr._var_indices(t, spec, what)
            return [t.names[j] for j in idx]
        text = text_of(spec)
        if text is not None:
            return [text]
        items = text_items(spec)
        if items is not None:
            return list(items[1])
        if type(spec) is np.ndarray and spec.dtype == bool:
            flat = spec.ravel(order="F")
            if flat.size != t.width:
                return None
            return [n for n, k in zip(t.names, flat) if k]
        if type(spec) is np.ndarray \
                and spec.dtype.kind in "biuf":
            out = []
            for x in spec.ravel(order="F"):
                if float(x) != int(x) \
                        or not 1 <= int(x) <= t.width:
                    return None
                out.append(t.names[int(x) - 1])
            return out
        return None

    def parse_pairs(rest, allowed):
        """Name-value pairs -> dict of canonical keys, or None
        when malformed (the owner then raises its own error)."""
        opts = {}
        rest = list(rest)
        while rest:
            key = text_of(rest.pop(0))
            if key is None or not rest:
                return None
            canon = allowed.get(key.strip().lower())
            if canon is None or canon in opts:
                return None
            opts[canon] = rest.pop(0)
        return opts

    def copy_cols(t):
        return [_mr._copy_value(c) for c in t.cols]

    def slice_col(col, rows):
        return _mr._slice_column(col, list(rows))

    # ------------------------------------------ column values
    def col_values(col):
        """(values, kind) for grouping: one hashable per row,
        missing as None (numeric NaN keeps its float so the
        caller can tell), kind for ordering and rebuilding."""
        if type(col) is np.ndarray:
            if col.shape[1] != 1:
                return None, None
            if col.dtype == bool:
                return [bool(x) for x in col[:, 0]], "logical"
            return [float(x) for x in col[:, 0]], "numeric"
        if isinstance(col, CategoricalArray):
            return [row[0] for row in col.data], "categorical"
        if isinstance(col, StringArray):
            return [row[0] for row in col.data], "string"
        if isinstance(col, (DateTimeArray, DurationArray,
                            CalendarDurationArray)):
            return [row[0] for row in col.data], \
                type(col).__name__
        if isinstance(col, CellArray):
            vals = []
            for row in col.data:
                v = row[0] if row else None
                text = text_of(v)
                if text is not None:
                    vals.append(text)
                elif type(v) is np.ndarray and v.size == 1:
                    vals.append(float(v.ravel()[0]))
                elif type(v) is np.ndarray and v.size == 0:
                    vals.append(None)
                else:
                    return None, None
            return vals, "cell"
        return None, None

    def is_missing(v, kind):
        return v is None or (isinstance(v, float)
                             and math.isnan(v))

    def category_order(col, vals, kind):
        """Distinct values in documented group order: sorted
        ascending, categorical in category order, missing
        last."""
        seen = []
        for v in vals:
            if is_missing(v, kind):
                if not any(is_missing(s, kind) for s in seen):
                    seen.append(v)
            elif v not in seen:
                seen.append(v)
        present = [v for v in seen if not is_missing(v, kind)]
        missing = [v for v in seen if is_missing(v, kind)]
        if kind == "categorical" \
                and isinstance(col, CategoricalArray):
            present.sort(key=lambda v: col.cats.index(v)
                         if v in col.cats else len(col.cats))
        else:
            present.sort()
        return present + missing

    def rebuild_column(col, kind, values):
        """A grouping column holding `values` in col's type."""
        if kind == "numeric":
            return np.array([[float(v)] for v in values],
                            dtype=float).reshape(-1, 1)
        if kind == "logical":
            return np.array([[bool(v)] for v in values],
                            dtype=bool).reshape(-1, 1)
        if kind == "categorical":
            return CategoricalArray(
                [[v] for v in values], list(col.cats),
                col.ordinal)
        if kind == "string":
            return StringArray([[v] for v in values])
        if kind == "cell":
            return CellArray([[v] for v in values])
        return col._spawn([[v] for v in values])

    # -------------------------------------------------- D01
    PIVOT_METHODS = ("sum", "mean", "median", "mode", "var",
                     "std", "min", "max", "range",
                     "nummissing", "numunique", "nnz",
                     "count")

    def aggregate(method, values):
        """One pivot cell; named methods omit NaN data, as in
        groupsummary. Empty selection is NaN (0 for count)."""
        vals = [v for v in values if not math.isnan(v)]
        if method == "count":
            return float(len(vals))
        if method == "nummissing":
            return float(len(values) - len(vals))
        if not vals:
            return float("nan")
        x = np.array(vals, dtype=float)
        if method == "sum":
            return float(x.sum())
        if method == "mean":
            return float(x.mean())
        if method == "median":
            return float(np.median(x))
        if method == "mode":
            uniq, counts = np.unique(x, return_counts=True)
            return float(uniq[int(np.argmax(counts))])
        if method == "var":
            return float(x.var(ddof=1)) if len(x) > 1 else 0.0
        if method == "std":
            return float(x.std(ddof=1)) if len(x) > 1 else 0.0
        if method == "min":
            return float(x.min())
        if method == "max":
            return float(x.max())
        if method == "range":
            return float(x.max() - x.min())
        if method == "numunique":
            return float(len(np.unique(x)))
        if method == "nnz":
            return float(np.count_nonzero(x))
        err("pivot", f"روش {method!r} شناخته نیست")

    def value_label(v, kind):
        if is_missing(v, kind):
            return "Missing"
        if kind == "logical":
            return "true" if v else "false"
        if isinstance(v, float):
            if v == int(v) and abs(v) < 1e15:
                return str(int(v))
            return repr(v)
        return str(v)

    def timetable_as_table(tt):
        """tt as a plain table with its row times as the first
        variable (groupsummary/pivot output is a table)."""
        names = [tt.time_name] + list(tt.names)
        cols = [_mr._copy_value(tt.rowtimes)] + copy_cols(tt)
        return TableArray(names, cols, tt.rownames)

    def h_pivot(it, a, requested):
        if not a or not isinstance(a[0], TableArray):
            return None  # vector form stays with its owner
        t = a[0]
        if t.is_timetable:
            t = timetable_as_table(t)
        opts = parse_pairs(a[1:], {
            "rows": "Rows", "columns": "Columns",
            "datavariable": "DataVariable",
            "method": "Method",
            "includemissinggroups": "IncludeMissingGroups",
            "includeemptygroups": "IncludeEmptyGroups"})
        if opts is None:
            err("pivot",
                "pivot(T,'Rows',vars,'Columns',var,"
                "'DataVariable',var,'Method',method)؛ گزینه‌ها "
                "Rows و Columns و DataVariable و Method و "
                "IncludeMissingGroups و IncludeEmptyGroups است")
        method = opts.get("Method", "mean")
        handle = None
        if type(method).__name__ == "FunctionHandle":
            handle, method = method, None
        else:
            method = text_of(method)
            if method is None or method.strip().lower() \
                    not in PIVOT_METHODS:
                err("pivot",
                    "Method یکی از " + " و ".join(PIVOT_METHODS)
                    + " یا دستگیرهٔ تابع است")
            method = method.strip().lower()
        include_missing = truthy(
            opts.get("IncludeMissingGroups", True))
        include_empty = truthy(
            opts.get("IncludeEmptyGroups", False))

        used = []

        def resolve(key, default_count):
            if key in opts:
                names = var_names_of(t, opts[key], key)
                if names is None:
                    err("pivot", f"{key} نام یا اندیس متغیر است")
                for n in names:
                    if n not in t.names:
                        err("pivot",
                            f"متغیر {n!r} در جدول نیست؛ "
                            f"متغیرها: {', '.join(t.names)}")
                used.extend(names)
                return names
            out = []
            for n in t.names:
                if n not in used and len(out) < default_count:
                    out.append(n)
            used.extend(out)
            return out

        row_names = resolve("Rows", 1)
        col_names = resolve("Columns", 1) \
            if "Columns" in opts or "DataVariable" not in opts \
            else []
        data_names = resolve("DataVariable", 1) \
            if "DataVariable" in opts or method != "count" \
            else []
        if not row_names:
            err("pivot", "Rows دست‌کم یک متغیر می‌خواهد")
        if not data_names and method != "count" \
                and handle is None:
            err("pivot", "DataVariable متغیر داده می‌خواهد")

        def grouping(names):
            specs = []
            for n in names:
                col = t.cols[t.names.index(n)]
                vals, kind = col_values(col)
                if vals is None:
                    err("pivot",
                        f"متغیر گروه‌بندی {n!r} تک‌ستونی عددی یا "
                        "متنی یا رده‌ای باشد")
                specs.append((n, col, vals, kind))
            return specs

        row_specs = grouping(row_names)
        col_specs = grouping(col_names)
        data_cols = []
        for n in data_names:
            col = t.cols[t.names.index(n)]
            if type(col) is not np.ndarray \
                    or col.dtype == bool or col.shape[1] != 1:
                err("pivot",
                    f"متغیر داده {n!r} عددی تک‌ستونی باشد")
            data_cols.append([float(x) for x in col[:, 0]])

        def combos(specs, rows):
            """(combo tuple -> row indices, ordered combos)."""
            buckets = {}
            for i in rows:
                key = tuple(
                    None if is_missing(spec[2][i], spec[3])
                    else spec[2][i] for spec in specs)
                buckets.setdefault(key, []).append(i)
            if include_empty and specs:
                axes = [category_order(spec[1], spec[2],
                                       spec[3])
                        for spec in specs]
                axes = [[None if is_missing(v, spec[3]) else v
                         for v in axis]
                        for axis, spec in zip(axes, specs)]
                ordered = [()]
                for axis in axes:
                    ordered = [prefix + (v,)
                               for prefix in ordered
                               for v in axis]
                for key in ordered:
                    buckets.setdefault(key, [])
            else:
                axes = [category_order(spec[1], spec[2],
                                       spec[3])
                        for spec in specs]
                rank = []
                for axis, spec in zip(axes, specs):
                    rank.append({
                        (None if is_missing(v, spec[3]) else v): k
                        for k, v in enumerate(axis)})
                ordered = sorted(
                    buckets,
                    key=lambda key: tuple(
                        rank[j][key[j]]
                        for j in range(len(specs))))
            return buckets, ordered

        rows = list(range(t.height))
        if not include_missing:
            rows = [i for i in rows
                    if all(not is_missing(spec[2][i], spec[3])
                           for spec in row_specs + col_specs)]
        row_buckets, row_combos = combos(row_specs, rows)
        if col_specs:
            col_buckets, col_combos = combos(col_specs, rows)
        else:
            col_buckets, col_combos = {(): rows}, [()]

        names, cols = [], []
        for j, spec in enumerate(row_specs):
            names.append(spec[0])
            cols.append(rebuild_column(
                spec[1], spec[3],
                [key[j] for key in row_combos]))
        taken = set(names)
        cell_rows = {}
        for r_key in row_combos:
            in_row = set(row_buckets.get(r_key, []))
            for c_key in col_combos:
                cell_rows[(r_key, c_key)] = [
                    i for i in col_buckets.get(c_key, [])
                    if i in in_row]
        data_iter = list(zip(data_names, data_cols)) \
            or [("Count", None)]
        for data_name, data_vals in data_iter:
            for c_key in col_combos:
                if col_specs:
                    label = "_".join(
                        value_label(c_key[j], col_specs[j][3])
                        for j in range(len(col_specs)))
                    base = label if len(data_iter) == 1 \
                        else f"{data_name}_{label}"
                else:
                    base = data_name
                name = _mr._modify_varname(base, taken)
                taken.add(name)
                names.append(name)
                out = []
                for r_key in row_combos:
                    idx = cell_rows[(r_key, c_key)]
                    if data_vals is None:
                        out.append(float(len(idx)))
                    elif handle is not None:
                        vec = np.array(
                            [[data_vals[i]] for i in idx],
                            dtype=float).reshape(-1, 1)
                        got = it.call_handle(handle, [vec], 1)
                        if isinstance(got, tuple):
                            got = got[0]
                        arr = np.asarray(got, dtype=float)
                        if arr.size != 1:
                            err("pivot",
                                "دستگیرهٔ Method اسکالر "
                                "برمی‌گرداند")
                        out.append(float(arr.ravel()[0]))
                    else:
                        out.append(aggregate(
                            method,
                            [data_vals[i] for i in idx]))
                cols.append(np.array(
                    [[v] for v in out],
                    dtype=float).reshape(-1, 1))
        return outs(requested, [TableArray(names, cols)])

    # ------------------------------------------- D02/D04/D07
    GS_METHODS = ("sum", "mean", "median", "mode", "var",
                  "std", "min", "max", "range", "nummissing",
                  "numunique", "nnz")
    GS_OPTIONS = ("includemissinggroups", "includeemptygroups",
                  "includededge")

    def resolve_selectors(t, args, first=1):
        """Selector arguments replaced by explicit name cells."""
        out = list(args)
        changed = False
        for i in range(first, len(out)):
            if is_selector(out[i]):
                names = var_names_of(t, out[i], "vars")
                out[i] = CellArray([list(names)])
                changed = True
        return out, changed

    def empty_groupsummary(it, t, a, requested, counts_only):
        """0-row groupsummary/groupcounts output (D07): group
        variables and GroupCount (and Percent / method
        columns) with zero rows, instead of an error."""
        group_names = var_names_of(t, a[1], "groupvars")
        if not group_names:
            return None
        rest = list(a[2:])
        options = {}
        while len(rest) >= 2:
            key = text_of(rest[-2])
            if key is None or key.strip().lower() \
                    not in GS_OPTIONS:
                break
            options[key.strip().lower()] = rest[-1]
            rest = rest[:-2]
        if truthy(options.get("includeemptygroups", False)):
            return None  # owner decides empty-group combos
        names, cols = [], []
        for n in group_names:
            if n not in t.names:
                err("groupsummary",
                    f"متغیر {n!r} در جدول نیست")
            names.append(n)
            cols.append(slice_col(t.cols[t.names.index(n)],
                                  []))
        names.append("GroupCount")
        cols.append(np.empty((0, 1)))
        if counts_only:
            if rest:
                return None
            names.append("Percent")
            cols.append(np.empty((0, 1)))
            return outs(requested, [TableArray(names, cols)])
        methods = []
        datavars = None
        if rest:
            head = rest.pop(0)
            text = text_of(head)
            if text is not None and text.strip().lower() \
                    in GS_METHODS + ("all",):
                key = text.strip().lower()
                methods = list(GS_METHODS) if key == "all" \
                    else [key]
            elif type(head).__name__ == "FunctionHandle":
                methods = [("handle", head)]
            elif isinstance(head, CellArray):
                for item in head.flat_column_major():
                    item_text = text_of(item)
                    if item_text is not None and \
                            item_text.strip().lower() \
                            in GS_METHODS:
                        methods.append(
                            item_text.strip().lower())
                    elif type(item).__name__ \
                            == "FunctionHandle":
                        methods.append(("handle", item))
                    else:
                        return None
            else:
                return None  # bins or unknown: owner errors
        if rest:
            datavars = rest.pop(0)
        if rest:
            return None
        if methods:
            if datavars is None:
                data_names = [
                    n for n in t.names
                    if n not in group_names
                    and type(t.cols[t.names.index(n)])
                    is np.ndarray
                    and t.cols[t.names.index(n)].dtype.kind
                    in "biuf"]
            else:
                data_names = var_names_of(t, datavars,
                                          "datavars")
                if data_names is None:
                    return None
            fun_no = 0
            for method in methods:
                if isinstance(method, tuple):
                    fun_no += 1
                    prefix = f"fun{fun_no}"
                else:
                    prefix = method
                for n in data_names:
                    col = t.cols[t.names.index(n)]
                    width = col.shape[1] \
                        if type(col) is np.ndarray else 1
                    for _ in range(width):
                        names.append(f"{prefix}_{n}")
                        cols.append(np.empty((0, 1)))
        return outs(requested, [TableArray(names, cols)])

    def make_group_handler(counts_only):
        def handler(it, a, requested):
            if not a or not isinstance(a[0], TableArray):
                return None
            t = a[0]
            args = list(a)
            if t.is_timetable:
                t = timetable_as_table(t)
                args[0] = t
            args, _changed = resolve_selectors(t, args)
            if t.height == 0 and len(args) >= 2:
                out = empty_groupsummary(
                    it, t, args, requested, counts_only)
                if out is not None:
                    return out
            if args == list(a):
                return None
            return orig(it, "groupcounts" if counts_only
                        else "groupsummary", args, requested)
        return handler

    def h_varfun_rowfun(name):
        def handler(it, a, requested):
            if len(a) < 2 or not isinstance(a[1], TableArray):
                return None
            t = a[1]
            args = list(a)
            changed = False
            for i in range(2, len(args) - 1):
                key = text_of(args[i])
                if key is not None and key.strip().lower() in (
                        "inputvariables", "groupingvariables",
                        "constantvariables") \
                        and is_selector(args[i + 1]):
                    names = var_names_of(t, args[i + 1], key)
                    args[i + 1] = CellArray([list(names)])
                    changed = True
            if not changed:
                return None
            return orig(it, name, args, requested)
        return handler

    def h_group_filter_transform(name):
        def handler(it, a, requested):
            if not a or not isinstance(a[0], TableArray):
                return None
            args, changed = resolve_selectors(a[0], list(a))
            if not changed:
                return None
            return orig(it, name, args, requested)
        return handler

    # ----------------------------------------------- D05/D06
    JOIN_KEYS = {"keys": "Keys", "leftkeys": "LeftKeys",
                 "rightkeys": "RightKeys",
                 "leftvariables": "LeftVariables",
                 "rightvariables": "RightVariables",
                 "type": "Type", "mergekeys": "MergeKeys",
                 "sortkeys": "SortKeys",
                 "fillvalues": "FillValues"}

    def fill_missing_cells(t, ileft, iright, fill):
        """outerjoin FillValues: missing cells of unmatched
        rows take the fill value where the type allows."""
        unmatched = [i for i in range(t.height)
                     if ileft[i] == 0 or iright[i] == 0]
        if not unmatched:
            return t
        if isinstance(fill, CellArray):
            items = fill.flat_column_major()
            if len(items) != t.width:
                err("outerjoin",
                    "FillValues سلولی به شمار متغیرهای خروجی "
                    f"({t.width}) عنصر می‌خواهد")
            fills = items
        else:
            fills = [fill] * t.width
        cols = copy_cols(t)
        for j, col in enumerate(cols):
            fv = fills[j]
            if type(col) is np.ndarray and col.dtype != bool:
                if type(fv) is np.ndarray and fv.size == 1:
                    out = col.astype(float).copy()
                    for i in unmatched:
                        out[i][np.isnan(out[i])] = \
                            float(fv.ravel()[0])
                    cols[j] = out
            elif type(col) is np.ndarray:  # logical
                if type(fv) is np.ndarray and fv.size == 1:
                    out = col.copy()
                    for i in unmatched:
                        out[i, :] = bool(fv.ravel()[0])
                    cols[j] = out
            elif isinstance(col, CellArray):
                rows = [list(r) for r in col.data]
                for i in unmatched:
                    for k in range(len(rows[i])):
                        cell = rows[i][k]
                        if type(cell) is np.ndarray \
                                and cell.size == 0:
                            rows[i][k] = _mr._copy_value(fv)
                cols[j] = CellArray(rows)
            elif isinstance(col, StringArray):
                text = text_of(fv)
                if text is not None:
                    rows = [list(r) for r in col.data]
                    for i in unmatched:
                        rows[i] = [text if x is None else x
                                   for x in rows[i]]
                    cols[j] = col._spawn(rows)
            elif isinstance(col, CategoricalArray):
                text = text_of(fv)
                if text is not None:
                    cats = list(col.cats)
                    if text not in cats:
                        if col.ordinal:
                            err("outerjoin",
                                "FillValues ردهٔ تازه در "
                                "categorical ترتیبی نمی‌نشیند")
                        cats.append(text)
                    rows = [list(r) for r in col.data]
                    for i in unmatched:
                        rows[i] = [text if x is None else x
                                   for x in rows[i]]
                    cols[j] = CategoricalArray(
                        rows, cats, col.ordinal)
            elif isinstance(col, (DateTimeArray,
                                  DurationArray)):
                if type(fv) is type(col) and fv.size == 1:
                    rows = [list(r) for r in col.data]
                    for i in unmatched:
                        rows[i] = [
                            float(fv.data[0][0])
                            if x is None or math.isnan(x) else x
                            for x in rows[i]]
                    cols[j] = col._spawn(rows)
        return t._like(list(t.names), cols)

    def make_join_handler(name):
        def handler(it, a, requested):
            if len(a) < 2 or not isinstance(a[0], TableArray) \
                    or not isinstance(a[1], TableArray):
                return None
            left, right = a[0], a[1]
            opts = parse_pairs(a[2:], JOIN_KEYS)
            if opts is None:
                return None
            args = list(a)
            fill = opts.get("FillValues")
            if name == "innerjoin" and fill is not None:
                err("innerjoin",
                    "FillValues فقط مال outerjoin است")
            if fill is not None:
                args = [left, right]
                rest = list(a[2:])
                for i in range(0, len(rest), 2):
                    if text_of(rest[i]).strip().lower() \
                            != "fillvalues":
                        args += [rest[i], rest[i + 1]]
            common = [n for n in left.names if n in right.names]
            if not common and left.rownames and right.rownames \
                    and "Keys" not in opts \
                    and "LeftKeys" not in opts \
                    and "RightKeys" not in opts:
                # D06: no common variables -> row names are
                # the keys (documented default)
                label = getattr(left, "dim_names", None)
                label = label[0] if label else "Row"
                args = args + ["Keys", label]
            if fill is None:
                if args == list(a):
                    return None
                return orig(it, name, args, requested)
            it._nout_stack.append(3)
            try:
                out = orig(it, name, args, 3)
            finally:
                it._nout_stack.pop()
            values = list(out) if isinstance(out, tuple) \
                else [out]
            ileft = [int(x) for x in
                     np.asarray(values[1]).ravel(order="F")]
            iright = [int(x) for x in
                      np.asarray(values[2]).ravel(order="F")]
            values[0] = fill_missing_cells(
                values[0], ileft, iright, fill)
            return outs(requested, values)
        return handler

    # -------------------------------------------------- D09
    def h_synchronize(it, a, requested):
        series = []
        for v in a:
            if isinstance(v, TableArray) and v.is_timetable:
                series.append(v)
            else:
                break
        if len(series) < 2:
            return None
        args = list(a)
        for i in range(len(series), len(args)):
            text = text_of(args[i])
            if text is not None and text.strip().lower() \
                    == "commonrange":
                spans = [[float(r[0]) for r in tt.rowtimes.data]
                         for tt in series]
                if any(not s for s in spans):
                    err("synchronize",
                        "commonrange با timetable تهی معنا "
                        "ندارد")
                lo = max(s[0] for s in spans)
                hi = min(s[-1] for s in spans)
                union = sorted({x for s in spans for x in s
                                if lo <= x <= hi})
                args[i] = series[0].rowtimes._spawn(
                    [[x] for x in union])
                return orig(it, "synchronize", args, requested)
        return None

    # -------------------------------------------------- D10
    AGG_METHODS = ("mean", "sum", "prod", "min", "max",
                   "count", "firstvalue", "lastvalue")

    def h_retime(it, a, requested):
        if len(a) < 2 or not isinstance(a[0], TableArray) \
                or not a[0].is_timetable:
            return None
        tt = a[0]
        args = list(a)
        method = None
        if len(args) > 2 and text_of(args[2]) is not None:
            method = text_of(args[2]).strip().lower()
            if method == "none":
                # documented 'none': no fill, no interpolation
                args[2] = "fillwithmissing"
                method = "fillwithmissing"
        end_values = None
        have_end = False
        rest = []
        i = 2
        while i < len(args):
            key = text_of(args[i]) if i + 1 < len(args) \
                else None
            if key is not None and key.strip().lower() \
                    == "endvalues":
                end_values = args[i + 1]
                have_end = True
                i += 2
                continue
            rest.append(args[i])
            i += 1
        if not have_end:
            if args == list(a):
                return None
            return orig(it, "retime", args, requested)
        if method in AGG_METHODS:
            err("retime",
                "EndValues با روش تجمیعی معنا ندارد؛ مال "
                "روش‌های درون‌یابی و پرکردن است")
        args = list(a[:2]) + rest
        if len(args) > 2 and text_of(args[2]) is not None \
                and text_of(args[2]).strip().lower() == "none":
            args[2] = "fillwithmissing"
        out = orig(it, "retime", args, requested)
        if not isinstance(out, TableArray) \
                or not out.is_timetable:
            return out
        old = [float(r[0]) for r in tt.rowtimes.data]
        new = [float(r[0]) for r in out.rowtimes.data]
        if not old:
            return out
        outside = [i for i, x in enumerate(new)
                   if x < old[0] or x > old[-1]]
        if not outside:
            return out
        extrap = text_of(end_values) is not None and \
            text_of(end_values).strip().lower() == "extrap"
        cols = copy_cols(out)
        for j, col in enumerate(cols):
            src = tt.cols[j] if j < len(tt.cols) else None
            if type(col) is np.ndarray and col.dtype != bool:
                out_col = col.astype(float).copy()
                for i in outside:
                    for k in range(out_col.shape[1]):
                        if not math.isnan(out_col[i, k]):
                            continue
                        if extrap:
                            if method not in (None, "linear"):
                                err("retime",
                                    "EndValues 'extrap' فقط با "
                                    "'linear' است")
                            xs = np.array(old)
                            ys = np.asarray(
                                src[:, k], dtype=float)
                            if len(xs) < 2:
                                continue
                            if new[i] < old[0]:
                                slope = (ys[1] - ys[0]) / \
                                    (xs[1] - xs[0])
                                out_col[i, k] = ys[0] + slope \
                                    * (new[i] - xs[0])
                            else:
                                slope = (ys[-1] - ys[-2]) / \
                                    (xs[-1] - xs[-2])
                                out_col[i, k] = ys[-1] + slope \
                                    * (new[i] - xs[-1])
                        elif type(end_values) is np.ndarray \
                                and end_values.size == 1:
                            out_col[i, k] = float(
                                end_values.ravel()[0])
                cols[j] = out_col
            elif isinstance(col, StringArray):
                text = text_of(end_values)
                if text is not None and not extrap:
                    rows = [list(r) for r in col.data]
                    for i in outside:
                        rows[i] = [text if x is None else x
                                   for x in rows[i]]
                    cols[j] = col._spawn(rows)
            elif isinstance(col, (DateTimeArray,
                                  DurationArray)):
                if type(end_values) is type(col) \
                        and end_values.size == 1:
                    rows = [list(r) for r in col.data]
                    for i in outside:
                        rows[i] = [
                            float(end_values.data[0][0])
                            if x is None or math.isnan(x) else x
                            for x in rows[i]]
                    cols[j] = col._spawn(rows)
            elif isinstance(col, CellArray):
                rows = [list(r) for r in col.data]
                for i in outside:
                    for k in range(len(rows[i])):
                        cell = rows[i][k]
                        if type(cell) is np.ndarray \
                                and cell.size == 0:
                            rows[i][k] = _mr._copy_value(
                                end_values)
                cols[j] = CellArray(rows)
        return out._like(list(out.names), cols)

    # ------------------------------------------- D07 addvars
    def h_addvars(it, a, requested):
        if not a or not isinstance(a[0], TableArray):
            return None
        t = a[0]
        if t.width or t.height or t.rownames \
                or t.rowtimes is not None:
            return None
        cols_in, names = [], None
        i = 1
        while i < len(a):
            key = text_of(a[i])
            if key is not None and key.strip().lower() in (
                    "newvariablenames", "before", "after"):
                if i + 1 >= len(a):
                    return None
                if key.strip().lower() == "newvariablenames":
                    items = text_items(a[i + 1])
                    if items is None:
                        return None
                    names = list(items[1])
                else:
                    return None  # no anchor in an empty table
                i += 2
                continue
            cols_in.append(a[i])
            i += 1
        if not cols_in:
            return None
        if names is None:
            names = [f"Var{k + 1}" for k in range(len(cols_in))]
        if len(names) != len(cols_in):
            err("addvars",
                "شمار نام‌ها با ستون‌ها نمی‌خواند")
        cols, height = [], None
        for n, v in zip(names, cols_in):
            col, height = _mr._normalize_table_column(
                v, height, n)
            cols.append(col)
        return outs(requested, [t._like(names, cols)])

    HANDLERS = {
        "pivot": h_pivot,
        "groupsummary": make_group_handler(False),
        "groupcounts": make_group_handler(True),
        "varfun": h_varfun_rowfun("varfun"),
        "rowfun": h_varfun_rowfun("rowfun"),
        "groupfilter": h_group_filter_transform("groupfilter"),
        "grouptransform":
            h_group_filter_transform("grouptransform"),
        "innerjoin": make_join_handler("innerjoin"),
        "outerjoin": make_join_handler("outerjoin"),
        "synchronize": h_synchronize,
        "retime": h_retime,
        "addvars": h_addvars,
    }

    _ORIG = {}

    def orig(it, name, args, requested):
        return _ORIG["call_named"](it, name, args, requested)

    # ------------------------------------------------ patches
    def install_patches():
        if getattr(_mr, "_compat1129_installed", False):
            return
        _mr._compat1129_installed = True
        Interp = _mr.Interpreter
        orig_call_named = Interp.call_named
        _ORIG["call_named"] = orig_call_named
        orig_eval_call = Interp.eval_call
        orig_exec_lassign = Interp.exec_lassign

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

        def eval_call(self, name, argnodes):
            # D08: array2table(X) names the variables X1, X2,
            # ... after the input array (documented default)
            if name == "array2table" and argnodes \
                    and argnodes[0][0] == "var" \
                    and guarded(self, name):
                args = self._eval_args(argnodes)
                if args and not any(
                        text_of(v) is not None and
                        text_of(v).strip().lower()
                        == "variablenames" for v in args[1:]):
                    value = args[0]
                    width = value.shape[1] \
                        if hasattr(value, "shape") \
                        and len(value.shape) > 1 else None
                    if width:
                        var = argnodes[0][1]
                        names = [f"{var}{k + 1}"
                                 for k in range(width)]
                        return orig_call_named(
                            self, name,
                            args + ["VariableNames",
                                    CellArray([names])],
                            self._nout_stack[-1])
                return orig_call_named(
                    self, name, args, self._nout_stack[-1])
            return orig_eval_call(self, name, argnodes)

        def exec_lassign(self, name, steps, expr):
            # D07: T = table(); T.A = [1;2] grows the empty
            # table to the variable's height (documented)
            base = self.env.get(name)
            if isinstance(base, TableArray) \
                    and not base.width and not base.height \
                    and not base.rownames \
                    and base.rowtimes is None \
                    and len(steps) == 1 \
                    and steps[0][0] in ("field", "fielddyn"):
                step = steps[0]
                if step[0] == "field":
                    field = step[1]
                else:
                    node = step[1]
                    field = node[1] if node[0] == "str" \
                        else text_of(self.eval_child(node))
                if field and field not in ("Properties",
                                           "Variables"):
                    val = self.eval_child(expr)
                    if isinstance(val, _mr.MultiOut):
                        if len(val) != 1:
                            raise EvalError(
                                "در یک متغیر جدول چند مقدار "
                                "نمی‌نشیند")
                        val = val[0]
                    if not (type(val) is np.ndarray
                            and val.size == 0):
                        col, _h = _mr._normalize_table_column(
                            val, None, field)
                        self.env[name] = base._like([field],
                                                    [col])
                        return
            return orig_exec_lassign(self, name, steps, expr)

        Interp.call_named = call_named
        Interp.eval_call = eval_call
        Interp.exec_lassign = exec_lassign

    install_patches()
    return {}
