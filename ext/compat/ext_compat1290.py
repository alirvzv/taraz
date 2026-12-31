# -*- coding: utf-8 -*-
"""Step 1290 (Lane 1, corpus/compatibility): table/timetable
defect classes D02-D05 of fuzz1286 (seed 12861286, 9,654 cases,
685 mismatches in 8 classes). D01/D06/D07/D08 are fixed in the
core (mr.py: direct table calculations, dimension-name dot
access, row-name trimming, istable/istimetable arity); this
module carries the surfaces owned by later-loading modules,
which a returned override from here could never replace
(ext_compat1290 sorts before ext_compat189/361/653):

- D02 rowfilter: a struct-operator hook so rowfilter('A') > 1
  builds the same condition struct rf.A > 1 builds in
  ext_compat653 (shared SQL fragment); core _table_rows
  evaluates the condition against a table.
- D03 preallocation: table/timetable 'Size'/'VariableTypes'
  intercepted at eval_call (ext_compat1098's ctor gave NaN for
  'double'/'single' and NaN seconds for 'duration', and
  rejected 'doublenan'/'singlenan'). Documented initial values:
  double/single 0, doublenan/singlenan NaN, duration 0 seconds,
  string <missing>, categorical <undefined>, datetime NaT.
- D04 time bins: groupsummary/groupcounts with a time-unit
  groupbins argument ('day', 'hour', 'minute', ...) on a
  datetime/duration grouping variable or a timetable's row
  times, intercepted at call_named; bins are bin-start values,
  groups sorted, missing excluded unless IncludeMissingGroups.
- D05 metadata: addprop/rmprop (new names) and T.Properties
  read intercepted at eval_child so the struct carries
  CustomProperties, VariableTypes and VariableContinuity and
  the documented {} defaults for VariableDescriptions/
  VariableUnits (ext_compat361's struct, which loads after
  this module, has none of those and defaults {''}).

Pinned, honestly: writing T.Properties.CustomProperties.<name>
or VariableContinuity through dot assignment still errors in
ext_compat361's assign_path, which intercepts Properties
before any hook here can run; custom properties also do not
survive MetaTable copy/_like rebuilds (subset, sort, joins).
addprop/rmprop and reading Properties.CustomProperties work.
"""
import math
import re
from datetime import datetime as _dt

_IDENT = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")
_TIME_UNITS = ("second", "minute", "hour", "day", "week",
               "month", "quarter", "year")
_FIXED_DAYS = {"second": 1.0 / 86400.0, "minute": 1.0 / 1440.0,
               "hour": 1.0 / 24.0, "day": 1.0, "week": 7.0}


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    StructArray = H["StructArray"]
    StringArray = H["StringArray"]
    TableArray = H["TableArray"]
    DateTimeArray = H["DateTimeArray"]
    DurationArray = H["DurationArray"]
    CategoricalArray = H["CategoricalArray"]

    import mr as _mr

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def text_items(v):
        return _mr._text_items(v)

    # ------------------------------------------ D02 rowfilter hook
    def rf_filter_column(v):
        """The single column of a rowfilter('A') filter struct,
        else None."""
        if isinstance(v, StructArray) and v.shape == (1, 1):
            d = v.data[0][0]
            if d.get("TarazRF") == "filter":
                names = text_items(d.get("VariableNames"))
                if names is not None and len(names[1]) == 1:
                    return names[1][0]
        return None

    def sql_literal(v):
        text = text_of(v)
        if text is not None:
            return "'" + text.replace("'", "''") + "'"
        if isinstance(v, StringArray) and v.size == 1:
            x = v.data[0][0]
            return None if x is None else \
                "'" + x.replace("'", "''") + "'"
        if isinstance(v, (DateTimeArray, DurationArray)) \
                and v.size == 1:
            # serial days; core _rowfilter_mask compares a
            # datetime/duration variable against this number
            return repr(float(v.data[0][0]))
        if isinstance(v, CategoricalArray) and v.size == 1:
            x = v.data[0][0]
            return None if x is None else \
                "'" + x.replace("'", "''") + "'"
        a = np.asarray(_mr.as_array(v))
        if a.size != 1:
            err("rowfilter", "مقدار مقایسه اسکالر است")
        x = a.ravel()[0]
        if a.dtype == bool:
            return "1" if x else "0"
        if isinstance(x, float) and math.isnan(x):
            return None
        return repr(float(x))

    def make_cond(col, op, value, fragment):
        return StructArray(
            ["TarazRF", "Column", "Operator", "Value", "SQL",
             "VariableNames"],
            [[{"TarazRF": "cond", "Column": col,
               "Operator": op, "Value": value, "SQL": fragment,
               "VariableNames": CellArray([[col]])}]])

    def comparison(col, op, value):
        sql_op = {"==": "=", "~=": "<>", "<": "<", "<=": "<=",
                  ">": ">", ">=": ">="}[op]
        other = rf_filter_column(value)
        if other is not None:
            return make_cond(
                col, sql_op, value,
                f'"{col}" {sql_op} "{other}"')
        literal = sql_literal(value)
        if literal is None:
            if sql_op == "=":
                fragment = f'"{col}" IS NULL'
            elif sql_op == "<>":
                fragment = f'"{col}" IS NOT NULL'
            else:
                err("rowfilter",
                    "مقایسه با missing فقط == و ~= است")
            return make_cond(col, sql_op, value, fragment)
        return make_cond(col, sql_op, value,
                         f'"{col}" {sql_op} {literal}')

    def binop_hook(op, lv, rv):
        if op not in ("==", "~=", "<", "<=", ">", ">="):
            return None
        col = rf_filter_column(lv)
        if col is not None:
            return comparison(col, op, rv)
        col = rf_filter_column(rv)
        if col is not None:
            flip = {"<": ">", "<=": ">=", ">": "<",
                    ">=": "<=", "==": "==", "~=": "~="}[op]
            return comparison(col, flip, lv)
        return None

    # ------------------------------------------ D05 addprop/rmprop
    _PREDEFINED = {
        "Description", "UserData", "DimensionNames",
        "VariableNames", "VariableDescriptions",
        "VariableUnits", "VariableContinuity", "RowNames",
        "RowTimes", "CustomProperties", "VariableTypes"}

    def prop_names(name, v):
        text = text_of(v)
        if text is not None:
            return [text]
        items = text_items(v)
        if items is None or any(x is None for x in items[1]):
            err(name, "نام ویژگی رشته یا سلول رشته‌هاست")
        return list(items[1])

    def addprop(it, a):
        name = "addprop"
        if len(a) != 3 or not isinstance(a[0], TableArray):
            err(name, "T = addprop(T, 'Name', 'table'|'variable')")
        t = a[0]
        names = prop_names(name, a[1])
        kinds = prop_names(name, a[2])
        if len(kinds) == 1:
            kinds = kinds * len(names)
        if len(kinds) != len(names):
            err(name, "برای هر نام یک نوع 'table' یا 'variable' بده")
        out = t.copy()
        # read from t, not out: MetaTable.copy (ext_compat361)
        # does not carry custom_properties across
        custom = dict(getattr(t, "custom_properties", None)
                      or {})
        for prop, kind in zip(names, kinds):
            if not _IDENT.match(prop or ""):
                err(name, f"نام ویژگی {prop!r} معتبر نیست")
            if prop in _PREDEFINED:
                err(name, f"{prop!r} ویژگی پیش‌تعریف‌شده است و "
                          "افزوده نمی‌شود")
            if prop in custom:
                err(name, f"ویژگی {prop!r} از پیش هست")
            kind = kind.strip().lower()
            if kind not in ("table", "variable"):
                err(name, "نوع ویژگی 'table' یا 'variable' است")
            custom[prop] = (kind, _mr._empty_array()
                            if kind == "table" else
                            CellArray(
                                [[_mr._empty_array()] * t.width]))
        out.custom_properties = custom
        return out

    def rmprop(it, a):
        name = "rmprop"
        if len(a) != 2 or not isinstance(a[0], TableArray):
            err(name, "T = rmprop(T, 'Name')")
        t = a[0]
        out = t.copy()
        custom = dict(getattr(t, "custom_properties", None)
                      or {})
        for prop in prop_names(name, a[1]):
            if prop not in custom:
                err(name, f"ویژگی سفارشی {prop!r} نیست")
            del custom[prop]
        out.custom_properties = custom or None
        return out

    # ------------------------------------------ D03 Size ctor
    def prealloc_column(name, type_name, m):
        t = type_name.strip().lower()
        if t == "double":
            return np.zeros((m, 1))
        if t == "doublenan":
            return np.full((m, 1), np.nan)
        if t == "single":
            return np.zeros((m, 1), dtype=np.float32)
        if t == "singlenan":
            return np.full((m, 1), np.nan, dtype=np.float32)
        if t in ("int8", "int16", "int32", "int64", "uint8",
                 "uint16", "uint32", "uint64"):
            return np.zeros((m, 1), dtype=np.dtype(t))
        if t == "logical":
            return np.zeros((m, 1), dtype=bool)
        if t == "string":
            return StringArray([[None]] * m)
        if t == "cellstr":
            return CellArray([[""]] * m)
        if t == "cell":
            return CellArray([[_mr._empty_array()]] * m)
        if t == "categorical":
            return CategoricalArray([[None]] * m, ())
        if t == "datetime":
            return DateTimeArray([[np.nan]] * m)
        if t == "duration":
            return DurationArray([[0.0]] * m)
        if t == "calendarduration":
            return _mr.CalendarDurationArray([[(0, 0, 0.0)]] * m)
        if t == "char":
            return StringArray([[""]] * m)
        if t == "struct":
            return StructArray([], [[{}]] * m)
        if t == "table":
            return CellArray([[TableArray([], [])]] * m)
        err(name, f"VariableTypes نوع {type_name!r} را "
                  "پشتیبانی نمی‌کند")

    def parse_pairs(name, args, allowed):
        opts = {}
        i = 0
        while i < len(args):
            key = text_of(args[i])
            if key is None or key.lower() not in allowed:
                return None
            if i + 1 >= len(args):
                err(name, f"'{key}' مقدار می‌خواهد")
            canon = allowed[key.lower()]
            if canon in opts:
                err(name, f"گزینهٔ '{canon}' دوبار آمده است")
            opts[canon] = args[i + 1]
            i += 2
        return opts

    def size_ctor(name, args):
        opts = parse_pairs(name, args[2:], {
            "variabletypes": "VariableTypes",
            "variablenames": "VariableNames",
            "rownames": "RowNames", "rowtimes": "RowTimes",
            "starttime": "StartTime", "timestep": "TimeStep",
            "samplerate": "SampleRate",
            "dimensionnames": "DimensionNames",
            "description": "Description",
            "userdata": "UserData",
            "variabledescriptions": "VariableDescriptions",
            "variableunits": "VariableUnits"})
        if opts is None:
            err(name, "صورت 'Size' فقط جفت نام-مقدار می‌گیرد: "
                      f"{name}('Size',[m n],'VariableTypes',"
                      "{...})")
        size_val = args[1] if len(args) > 1 else None
        if type(size_val) is not np.ndarray \
                or size_val.size != 2:
            err(name, "'Size' بردار [m n] است")
        m, n = (float(x) for x in size_val.ravel(order="F"))
        if m != int(m) or n != int(n) or m < 0 or n < 0:
            err(name, "'Size' شمار سطر و متغیر نامنفی است")
        m, n = int(m), int(n)
        if "VariableTypes" not in opts:
            err(name, "'Size' با 'VariableTypes' می‌آید")
        types = text_items(opts["VariableTypes"])
        if types is None or len(types[1]) != n:
            err(name, f"VariableTypes باید {n} نوع داشته باشد")
        cols = [prealloc_column(name, t, m) for t in types[1]]
        rest = []
        if "VariableNames" in opts:
            rest += ["VariableNames", opts["VariableNames"]]
        if "DimensionNames" in opts:
            rest += ["DimensionNames", opts["DimensionNames"]]
        if name == "table":
            if "RowNames" in opts:
                rest += ["RowNames", opts["RowNames"]]
            out = _mr._make_table(cols + rest)
        else:
            if "RowTimes" in opts:
                rowtimes = opts["RowTimes"]
                if not isinstance(
                        rowtimes,
                        (DateTimeArray, DurationArray)) \
                        or rowtimes.size != m:
                    err(name, f"RowTimes باید {m} زمان باشد")
            elif "StartTime" in opts and (
                    "TimeStep" in opts or "SampleRate" in opts):
                start = opts["StartTime"]
                if not isinstance(
                        start, (DateTimeArray, DurationArray)) \
                        or start.size != 1:
                    err(name, "StartTime یک زمان اسکالر است")
                if "TimeStep" in opts:
                    step = opts["TimeStep"]
                    if not isinstance(step, DurationArray) \
                            or step.size != 1:
                        err(name, "TimeStep یک duration "
                                  "اسکالر است")
                    dt = float(step.data[0][0])
                else:
                    rate = opts["SampleRate"]
                    if type(rate) is not np.ndarray \
                            or rate.size != 1 \
                            or float(rate.ravel()[0]) <= 0:
                        err(name, "SampleRate عدد مثبت است")
                    dt = 1.0 / (float(rate.ravel()[0]) * 86400.0)
                t0 = float(start.data[0][0])
                rowtimes = start._spawn(
                    [[t0 + k * dt] for k in range(m)])
            else:
                err(name, "timetable با 'Size' یا 'RowTimes' "
                          "می‌خواهد یا 'StartTime' با "
                          "'TimeStep'/'SampleRate'")
            out = _mr._make_timetable([rowtimes] + cols + rest)
        for opt, attr in (("Description", "description"),
                          ("UserData", "user_data"),
                          ("VariableDescriptions",
                           "var_descriptions"),
                          ("VariableUnits", "var_units")):
            if opt in opts and hasattr(out, attr):
                val = opts[opt]
                if attr in ("var_descriptions", "var_units"):
                    items = text_items(val)
                    if items is None or len(items[1]) != n:
                        err(name, f"{opt} باید {n} نام باشد")
                    setattr(out, attr, list(items[1]))
                elif attr == "description":
                    text = text_of(val)
                    if text is None:
                        err(name, "Description رشته است")
                    out.description = text
                else:
                    out.user_data = _mr._copy_value(val)
        return out

    # ------------------------------------------ D04 time bins
    def bin_serial(x, unit, is_datetime):
        """Bin-start serial (days) for one datetime/duration
        value; NaN stays NaN."""
        if x != x:
            return float("nan")
        if unit in _FIXED_DAYS and unit != "week":
            scale = 1.0 / _FIXED_DAYS[unit]
            return math.floor(x * scale + 1e-9) / scale
        if unit == "week":
            if is_datetime:
                # weeks start on Sunday (groupbins 'week')
                when = _mr._from_datenum(math.floor(x))
                offset = (when.weekday() + 1) % 7
                return math.floor(x) - offset
            return math.floor(x / 7.0) * 7.0
        if not is_datetime:
            err("groupsummary",
                f"دسته‌بندی duration با '{unit}' پشتیبانی "
                "نمی‌شود؛ 'second' تا 'week' هست")
        when = _mr._from_datenum(x)
        if unit == "month":
            start = _dt(when.year, when.month, 1)
        elif unit == "quarter":
            start = _dt(when.year,
                        3 * ((when.month - 1) // 3) + 1, 1)
        else:  # year
            start = _dt(when.year, 1, 1)
        return _mr._datenum_of(start)

    def group_keys(t, var, unit):
        """(key list, output column builder) for one grouping
        variable, binned when unit is a time unit."""
        if t.is_timetable and var == _mr._table_dimension_names(t)[0]:
            col = t.rowtimes
            is_dt = isinstance(col, DateTimeArray)
            keys = [bin_serial(float(row[0]), unit, is_dt)
                    for row in col.data]
            return keys, col
        if var not in t.names:
            err("groupsummary",
                f"متغیر گروه‌بندی {var!r} در جدول نیست")
        col = t.cols[t.names.index(var)]
        if unit is not None:
            if not isinstance(col, (DateTimeArray,
                                    DurationArray)):
                err("groupsummary",
                    f"دسته‌بندی زمانی '{unit}' متغیر datetime "
                    "یا duration می‌خواهد")
            is_dt = isinstance(col, DateTimeArray)
            keys = [bin_serial(float(row[0]), unit, is_dt)
                    for row in col.data]
            return keys, col
        if type(col) is np.ndarray:
            return [float(x) for x in col.ravel()], col
        if isinstance(col, (DateTimeArray, DurationArray)):
            return [float(row[0]) for row in col.data], col
        if isinstance(col, (StringArray, CategoricalArray)):
            return [row[0] for row in col.data], col
        if isinstance(col, CellArray):
            return [text_of(row[0]) for row in col.data], col
        err("groupsummary",
            f"متغیر گروه‌بندی {var!r} گروه‌پذیر نیست")

    def key_column(template, keys):
        if isinstance(template, DateTimeArray):
            return DateTimeArray([[k] for k in keys],
                                 template.fmt)
        if isinstance(template, DurationArray):
            return DurationArray([[k] for k in keys],
                                 template.unit)
        if isinstance(template, StringArray):
            return StringArray([[k] for k in keys])
        if isinstance(template, CategoricalArray):
            return CategoricalArray(
                [[k] for k in keys], template.cats,
                template.ordinal)
        if isinstance(template, CellArray):
            return CellArray([[k] for k in keys])
        return np.array([[float(k)] for k in keys])

    _METHODS = ("mean", "sum", "min", "max", "median", "std",
                "var", "range", "mode", "nummissing", "nnz",
                "numunique")

    def aggregate(method, values):
        """values: list of floats, NaN = missing (omitted except
        nummissing)."""
        present = [v for v in values if v == v]
        if method == "nummissing":
            return float(len(values) - len(present))
        if method == "nnz":
            return float(sum(1 for v in present if v != 0))
        if method == "numunique":
            return float(len(set(present)))
        if not present:
            return float("nan")
        a = np.array(present, dtype=float)
        if method == "mean":
            return float(a.mean())
        if method == "sum":
            return float(a.sum())
        if method == "min":
            return float(a.min())
        if method == "max":
            return float(a.max())
        if method == "median":
            return float(np.median(a))
        if method == "std":
            return float(a.std(ddof=1)) if len(a) > 1 else 0.0
        if method == "var":
            return float(a.var(ddof=1)) if len(a) > 1 else 0.0
        if method == "range":
            return float(a.max() - a.min())
        if method == "mode":
            vals, counts = np.unique(a, return_counts=True)
            return float(vals[int(np.argmax(counts))])
        err("groupsummary", f"روش {method!r} شناخته نیست")

    def data_values(t, var):
        if var not in t.names:
            err("groupsummary", f"متغیر داده {var!r} در جدول نیست")
        col = t.cols[t.names.index(var)]
        if type(col) is np.ndarray:
            if col.shape[1] != 1:
                err("groupsummary",
                    f"متغیر دادهٔ چندستونی {var!r} در دسته‌بندی "
                    "زمانی پشتیبانی نمی‌شود")
            return [float(x) for x in col.ravel()], col
        if isinstance(col, (DateTimeArray, DurationArray)):
            return [float(row[0]) for row in col.data], col
        err("groupsummary",
            f"متغیر داده {var!r} عددی نیست")

    def name_list_arg(name, v, what):
        text = text_of(v)
        if text is not None:
            return [text]
        items = text_items(v)
        if items is not None and all(x is not None
                                     for x in items[1]):
            return list(items[1])
        err(name, f"{what} نام یا سلول نام‌هاست")

    def time_bin_call(name, args):
        """groupsummary/groupcounts with time-unit groupbins,
        or None when this is not that form (delegate)."""
        if len(args) < 3 or not isinstance(args[0], TableArray):
            return None
        t = args[0]
        try:
            groupvars = name_list_arg(name, args[1], "groupvars")
        except EvalError:
            return None
        bins_raw = args[2]
        bin_text = text_of(bins_raw)
        if bin_text is not None:
            bins = [bin_text.strip().lower()] * len(groupvars)
        else:
            items = text_items(bins_raw)
            if items is None or len(items[1]) != len(groupvars):
                return None
            bins = [x.strip().lower() if x else None
                    for x in items[1]]
        if not any(b in _TIME_UNITS for b in bins):
            return None
        if any(b is not None and b not in _TIME_UNITS
               for b in bins):
            return None
        rest = list(args[3:])
        methods, datavars = [], []
        if name == "groupsummary":
            if not rest:
                err(name, "روش تجمیع لازم است: "
                          "groupsummary(T,groupvars,groupbins,"
                          "method,datavars)")
            methods = [m.strip().lower() for m in
                       name_list_arg(name, rest[0], "method")]
            rest = rest[1:]
            for m in methods:
                if m not in _METHODS:
                    err(name, f"روش {m!r} شناخته نیست")
            if rest and not (
                    text_of(rest[0]) is not None
                    and text_of(rest[0]).strip().lower() in (
                        "includemissinggroups",
                        "includeemptygroups")):
                datavars = name_list_arg(name, rest[0], "datavars")
                rest = rest[1:]
            if not datavars:
                datavars = [v for v in t.names
                            if v not in groupvars]
        opts = parse_pairs(name, rest, {
            "includemissinggroups": "IncludeMissingGroups",
            "includeemptygroups": "IncludeEmptyGroups"})
        if opts is None:
            err(name, "گزینهٔ ناشناخته در دسته‌بندی زمانی؛ "
                      "IncludeMissingGroups و "
                      "IncludeEmptyGroups هست")
        include_missing = False
        include_empty = False
        for key in ("IncludeMissingGroups",
                    "IncludeEmptyGroups"):
            if key in opts:
                v = opts[key]
                if type(v) is not np.ndarray or v.size != 1:
                    err(name, f"{key} منطقی اسکالر است")
                if key == "IncludeMissingGroups":
                    include_missing = bool(v.ravel()[0])
                else:
                    include_empty = bool(v.ravel()[0])
        per_var = [group_keys(t, var, unit)
                   for var, unit in zip(groupvars, bins)]
        keys_by_var = [keys for keys, _tpl in per_var]
        templates = [tpl for _keys, tpl in per_var]

        def is_missing(k):
            return k is None or (isinstance(k, float)
                                 and k != k)

        rows = {}
        order = []
        for i in range(t.height):
            key = tuple(keys[i] for keys in keys_by_var)
            if any(is_missing(k) for k in key) \
                    and not include_missing:
                continue
            # NaN keys hash unequal to themselves; normalise
            key = tuple(None if is_missing(k) else k
                        for k in key)
            if key not in rows:
                rows[key] = []
                order.append(key)
            rows[key].append(i)
        if include_empty and len(groupvars) == 1 \
                and bins[0] in _FIXED_DAYS:
            present = [k[0] for k in order if k[0] is not None]
            if present:
                step = _FIXED_DAYS[bins[0]]
                lo, hi = min(present), max(present)
                k = lo
                while k <= hi + step * 0.5:
                    if (k,) not in rows:
                        rows[(k,)] = []
                        order.append((k,))
                    k = round(k + step, 12)
        order.sort(key=lambda key: tuple(
            (1, 0.0) if k is None else
            (0, k) if isinstance(k, (int, float)) else (0, str(k))
            for k in key))
        out_names, out_cols = [], []
        single_time = len(groupvars) == 1 and t.is_timetable \
            and groupvars[0] == _mr._table_dimension_names(t)[0]
        for j, var in enumerate(groupvars):
            if single_time:
                continue
            out_names.append(var)
            out_cols.append(key_column(
                templates[j],
                [float("nan") if key[j] is None else key[j]
                 if isinstance(templates[j],
                               (DateTimeArray, DurationArray))
                 else key[j] for key in order]))
        counts = [float(len(rows[key])) for key in order]
        out_names.append("GroupCount")
        out_cols.append(np.array([[c] for c in counts]))
        if name == "groupcounts":
            total = float(t.height) or 1.0
            out_names.append("Percent")
            out_cols.append(np.array(
                [[100.0 * c / total] for c in counts]))
        else:
            for method in methods:
                for var in datavars:
                    values, template = data_values(t, var)
                    agg = [aggregate(
                        method, [values[i] for i in rows[key]])
                        for key in order]
                    out_names.append(f"{method}_{var}")
                    if isinstance(template, DurationArray) \
                            and method in ("mean", "sum", "min",
                                           "max", "median",
                                           "range"):
                        out_cols.append(DurationArray(
                            [[v] for v in agg], template.unit))
                    elif isinstance(template, DateTimeArray) \
                            and method in ("mean", "min", "max",
                                           "median"):
                        out_cols.append(DateTimeArray(
                            [[v] for v in agg], template.fmt))
                    else:
                        out_cols.append(
                            np.array([[v] for v in agg]))
        if single_time:
            rowtimes = key_column(
                templates[0],
                [float("nan") if key[0] is None else key[0]
                 for key in order])
            return TableArray(out_names, out_cols, None,
                              rowtimes, t.time_name)
        return TableArray(out_names, out_cols)

    # ------------------------------------------ patches
    if not getattr(_mr, "_compat1290_installed", False):
        _mr._compat1290_installed = True
        Interp = _mr.Interpreter

        hooks = getattr(_mr, "_STRUCT_BINOP_HOOKS", None)
        if hooks is None:
            hooks = []
            _mr._STRUCT_BINOP_HOOKS = hooks
        hooks.append(binop_hook)

        _orig_eval_child = Interp.eval_child

        def eval_child(self, node):
            # D05: T.Properties reads through the core struct
            # (CustomProperties/VariableTypes/VariableContinuity
            # and {} metadata defaults); ext_compat361 loads
            # after this module and would otherwise answer with
            # its narrower struct. The base is evaluated once.
            if isinstance(node, tuple) and len(node) == 4 \
                    and node[0] == "field" and not node[3] \
                    and node[2] == "Properties":
                base = _orig_eval_child(self, node[1])
                if isinstance(base, TableArray):
                    return _mr._table_properties_struct(base)
                return self._field_value(base, "Properties")
            return _orig_eval_child(self, node)

        Interp.eval_child = eval_child

        _orig_eval_call = Interp.eval_call

        def eval_call(self, name, argnodes):
            if name in ("table", "timetable") \
                    and name not in self.env \
                    and name not in self.functions \
                    and name not in self.classes \
                    and self._find_nested(name) is None:
                args = self._eval_args(argnodes)
                if args and (text_of(args[0]) or "").strip() \
                        .lower() == "size":
                    return size_ctor(name, args)
                hints = [nd[1] if nd[0] == "var" else None
                         for nd in argnodes]
                if name == "table":
                    return _mr._make_table(args, hints)
                return _mr._make_timetable(args, hints)
            return _orig_eval_call(self, name, argnodes)

        Interp.eval_call = eval_call

        _orig_call_named = Interp.call_named

        def call_named(self, name, args, requested=1):
            if name in ("groupsummary", "groupcounts") \
                    and name not in self.functions \
                    and name not in self.classes \
                    and self._find_nested(name) is None \
                    and self._find_plain_cached(name) is None:
                out = time_bin_call(name, args)
                if out is not None:
                    return out
            return _orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    cat = "جدول"
    return {
        "addprop": (addprop,
                    "T = addprop(T, 'Name', 'table')\n"
                    "ویژگی سفارشی به جدول یا تایم‌تیبل می‌افزاید؛ "
                    "نوع 'table' برای کل جدول و 'variable' برای "
                    "متغیرها. مقدار در "
                    "T.Properties.CustomProperties خوانده می‌شود.\n"
                    "مثال: T = table([1;2]); "
                    "T = addprop(T, 'Source', 'table')",
                    (3, 1), cat),
        "rmprop": (rmprop,
                   "T = rmprop(T, 'Name')\n"
                   "ویژگی سفارشی افزوده‌شده با addprop را از "
                   "جدول حذف می‌کند.\n"
                   "مثال: T = table([1;2]); "
                   "T = addprop(T, 'Source', 'table'); "
                   "T = rmprop(T, 'Source')",
                   (2, 1), cat),
    }
