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
- D04 time bins: originally intercepted here at call_named;
  since step 1468 the time-bin semantics live in
  ext_compat189 (groupsummary) and ext_compat241
  (groupcounts) and this module no longer intercepts them.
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

_IDENT = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")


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

    # غلام (گام ۱۴۶۸): اینترسپت D04 این‌جا حذف شد؛
    # بازه‌بندی زمانی groupsummary/groupcounts حالا در
    # خود ext_compat189 و ext_compat241 است (نام ستون
    # <unit>_<var>، IncludeMissingGroups پیش‌فرض true،
    # خروجی جدولی تایم‌تیبل) و دو مسیر واگرا نمی‌مانند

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
