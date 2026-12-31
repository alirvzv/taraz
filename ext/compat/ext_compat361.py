"""Plan-2 step 361 (Lane 1): table/categorical defects D1-D9 of
fuzz358-fa.md (2678 of 21617 elements), checked claim by claim
against the documented MathWorks contract.  One catalogue claim
did not survive that check and is rejected, not implemented:

- D5 grouptransform(T,'G','mean','X'): the grouptransform page
  documents G = grouptransform(T,groupvars,method[,datavars])
  with method one of 'zscore', 'norm', 'meancenter', 'rescale',
  'meanfill', 'linearfill' or a function handle.  'mean' is a
  groupsummary method, not a grouptransform method, so the table
  form is implemented for the documented methods and @mean, and
  'mean' is a named error (42 fuzz elements stay mismatched).

Implemented: D1 table/array2table/struct2table constructor
contract (duplicate variable names are an error, a scalar
variable beside a taller one is an error, variable names are
verbatim since R2019b -- spaces and a leading digit allowed,
'RowNames'/'DimensionNames' on array2table, 'AsArray'/'RowNames'/
'DimensionNames' on struct2table, DimensionNames stored);
D2 height/width on any array (R2020b), full Properties
(Description, UserData, DimensionNames, VariableNames,
VariableDescriptions, VariableUnits, RowNames as a column),
head/tail reject a non-integer k; D3 summary statistics struct
for tables and, since R2024b, for numeric/logical/categorical/
datetime/duration/string arrays (s = summary(A[,dim])); D4
innerjoin/outerjoin with Keys/LeftKeys/RightKeys, LeftVariables/
RightVariables, outerjoin 'Type' full/left/right and 'MergeKeys'
(default false: key variables stay separate as K_Tleft/K_Tright,
non-key clashes get the same suffixes), rows sorted by the key
variables, [T,ileft,iright] outputs; D5 grouptransform table
form (documented methods) and findgroups on categorical/text/
datetime/table inputs; D6 categorical from datetime/duration,
numeric valueset without catnames (names from the values),
duplicate catnames merging values, leading/trailing spaces
trimmed from text values and valueset, 'Protected' honoured
(isprotected, assignment and concatenation refuse new
categories); D7 countcats on a matrix counts per column,
reordercats() alphanumeric and numeric neworder, renamecats
two-argument and index forms with unknown-name errors, addcats
'Before'/'After' (ordinal without a position is an error),
mergecats ordinal non-consecutive error, removecats unknown
name error; D8 table2array keeps logical, table2struct unwraps
cell variables; D9 [T U] with a duplicate variable name is an
error.

Table metadata (DimensionNames, Description, VariableDescriptions,
VariableUnits, UserData) and the categorical Protected flag ride
on subclass instances (MetaTable, ProtectedCat), as in step 357;
core operations that rebuild a plain TableArray/CategoricalArray
drop them back to the defaults.  table()/timetable() calls bypass
BUILTINS in mr.py (eval_call routes them to _make_table for the
variable-name hints), so _make_table, Interpreter._field_value /
_assign_path / eval_child (Properties and T.('A B')), _typed_concat
(D9) and the categorical assignment paths are wrapped here, the
same monkeypatch pattern as ext_compat293/301/333.  A char matrix
cannot be represented in the core (char is a Python str, ['ab';'cd']
is already an error there), so categorical(char matrix) stays
unreachable; categorical('ab') is one element, as documented.

Invalid input raises EvalError, never a raw Python error.
No new builtin names.
"""
import math
import re


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    StructArray = H["StructArray"]
    TableArray = H["TableArray"]
    CategoricalArray = H["CategoricalArray"]
    DateTimeArray = H["DateTimeArray"]
    DurationArray = H["DurationArray"]

    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title
    CAT = CATEGORY.get("table", "جدول و داده")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # ------------------------------------------------------ subclasses
    class MetaTable(TableArray):
        """TableArray carrying the Properties metadata the core
        has no fields for."""

        def __init__(self, names, cols, rownames=None,
                     rowtimes=None, time_name="Time",
                     dim_names=None, description="",
                     var_descriptions=None, var_units=None,
                     user_data=None, height_override=None):
            super().__init__(names, cols, rownames, rowtimes,
                             time_name)
            self.dim_names = tuple(dim_names) if dim_names \
                else None
            self.description = description or ""
            self.var_descriptions = list(var_descriptions) \
                if var_descriptions is not None else None
            self.var_units = list(var_units) \
                if var_units is not None else None
            self.user_data = user_data
            # struct2table AsArray: one-row table whose variables
            # may themselves be taller than one row
            self.height_override = height_override

        @property
        def height(self):
            if self.height_override is not None:
                return self.height_override
            return super().height

        def _meta(self):
            return dict(dim_names=self.dim_names,
                        description=self.description,
                        var_descriptions=self.var_descriptions,
                        var_units=self.var_units,
                        user_data=self.user_data,
                        height_override=self.height_override)

        def copy(self):
            return MetaTable(
                self.names,
                [_mr._copy_value(c) for c in self.cols],
                self.rownames,
                _mr._copy_value(self.rowtimes)
                if self.rowtimes is not None else None,
                self.time_name, **self._meta())

        def _like(self, names, cols, rows=None, rownames=None):
            times = self.rowtimes
            if times is not None and rows is not None:
                times = _mr._slice_column(times, rows)
            if rownames is None and rows is not None \
                    and self.rownames:
                rownames = [self.rownames[i] for i in rows]
            elif rownames is None and rows is None:
                rownames = self.rownames
            meta = self._meta()
            for key in ("var_descriptions", "var_units"):
                vals = meta[key]
                if vals is not None and len(vals) == len(self.names):
                    by_name = dict(zip(self.names, vals))
                    meta[key] = [by_name.get(n, "") for n in names]
                elif vals is not None:
                    meta[key] = None
            return MetaTable(names, cols, rownames, times,
                             self.time_name, **meta)

    class ProtectedCat(CategoricalArray):
        protected = False

        def __init__(self, rows, cats=(), ordinal=False,
                     ncols=None, protected=None):
            super().__init__(rows, cats, ordinal, ncols=ncols)
            self.protected = bool(ordinal) if protected is None \
                else bool(protected)

        def _spawn(self, rows):
            return ProtectedCat(
                rows, self.cats, self.ordinal,
                ncols=len(rows[0]) if rows else self.shape[1],
                protected=self.protected)

    def as_meta(t, **meta):
        """t as a MetaTable, keeping any metadata it already has
        unless overridden."""
        base = t._meta() if isinstance(t, MetaTable) else {}
        base.update(meta)
        return MetaTable(t.names, t.cols, t.rownames, t.rowtimes,
                         t.time_name, **base)

    def meta_of(t):
        if isinstance(t, MetaTable):
            return t._meta()
        return dict(dim_names=None, description="",
                    var_descriptions=None, var_units=None,
                    user_data=None)

    def dim_names_of(t):
        meta = meta_of(t)
        if meta["dim_names"]:
            return list(meta["dim_names"])
        return [t.time_name if t.is_timetable else "Row",
                "Variables"]

    def as_protected(c, protected=None):
        if isinstance(c, ProtectedCat) and protected is None:
            return c
        return ProtectedCat(
            [list(r) for r in c.data], c.cats, c.ordinal,
            ncols=c.shape[1],
            protected=getattr(c, "protected", c.ordinal)
            if protected is None else protected)

    # ------------------------------------------------------ name lists
    def text_items(v):
        return _mr._text_items(v)

    def name_list(name, v, what, count=None, unique=True,
                  allow_empty=False):
        items = text_items(v)
        if items is None:
            err(name, f"{what} فهرست نام‌ها باشد، مثل {{'a','b'}}")
        names = items[1]
        if count is not None and len(names) != count:
            err(name, f"{what} باید {count} نام داشته باشد، "
                      f"{len(names)} داده شد")
        for n in names:
            if n is None or (n == "" and not allow_empty):
                err(name, f"{what} نام گمشده یا تهی نمی‌گیرد")
        if unique and len(set(names)) != len(names):
            dup = next(n for n in names if names.count(n) > 1)
            err(name, f"نام تکراری {dup!r} در {what}؛ "
                      f"Duplicate name: '{dup}'")
        return list(names)

    def check_var_names(name, names):
        for n in names:
            if n is None or n == "":
                err(name, "نام متغیر گمشده یا تهی نمی‌شود")
        if len(set(names)) != len(names):
            dup = next(n for n in names if names.count(n) > 1)
            err(name, f"نام متغیر تکراری {dup!r}؛ "
                      f"Duplicate table variable name: '{dup}'")
        return list(names)

    def check_row_names(name, rownames, height):
        if len(rownames) != height:
            err(name, f"RowNames باید {height} نام داشته باشد، "
                      f"{len(rownames)} داده شد")
        if len(set(rownames)) != len(rownames):
            err(name, "RowNames باید یکتا باشد")
        if any(r is None or r == "" for r in rownames):
            err(name, "RowNames نام گمشده یا تهی نمی‌گیرد")
        return list(rownames)

    def parse_table_options(name, args, allowed):
        """Split positional args from trailing/embedded
        'VariableNames', value style pairs (core table() accepts
        the pairs anywhere; a char variable spelled like an
        option name is read as the option, as in the core)."""
        cols_in, opts, hints_idx = [], {}, []
        i = 0
        while i < len(args):
            key = text_of(args[i])
            if key is not None and key.lower() in allowed:
                if i + 1 >= len(args):
                    err(name, f"'{key}' مقدار می‌خواهد")
                canon = allowed[key.lower()]
                if canon in opts:
                    err(name, f"گزینهٔ '{canon}' دوبار آمده است")
                opts[canon] = args[i + 1]
                i += 2
                continue
            hints_idx.append(i)
            cols_in.append(args[i])
            i += 1
        return cols_in, opts, hints_idx

    def normalize_column(name, v, var):
        """One table variable with no scalar broadcast: the
        documented constructor contract is that every variable
        has the same number of rows."""
        col, rows = _mr._normalize_table_column(v, None, var)
        return col, rows

    # ------------------------------------------------------ D1 table
    def make_table(args, var_names=None):
        cols_in, opts, hints_idx = parse_table_options(
            "table", list(args),
            {"variablenames": "VariableNames",
             "rownames": "RowNames",
             "dimensionnames": "DimensionNames"})
        if "VariableNames" in opts:
            names = name_list("table", opts["VariableNames"],
                              "VariableNames", count=len(cols_in),
                              unique=False)
            check_var_names("table", names)
        else:
            names, taken = [], set()
            for k in range(len(cols_in)):
                hint = None
                if var_names:
                    src = hints_idx[k]
                    if src < len(var_names):
                        hint = var_names[src]
                cand = hint or f"Var{k + 1}"
                # table(x,x): MATLAB makes the second name unique
                # (x_1); an explicit VariableNames duplicate is
                # the error above, a repeated hint is not.
                base, cand0, j = cand, cand, 0
                while cand in taken:
                    j += 1
                    cand = f"{base}_{j}"
                taken.add(cand)
                names.append(cand)
        cols, height = [], None
        for var, v in zip(names, cols_in):
            col, rows = normalize_column("table", v, var)
            if height is None:
                height = rows
            elif rows != height:
                err("table",
                    f"متغیر {var!r} {rows} سطر دارد ولی جدول "
                    f"{height} سطر است؛ همهٔ متغیرها هم‌شمار "
                    "سطر باشند (اسکالر پخش نمی‌شود)")
            cols.append(col)
        rownames = None
        if "RowNames" in opts:
            rownames = name_list("table", opts["RowNames"],
                                 "RowNames", unique=False)
            if height is None:
                height = len(rownames)
            check_row_names("table", rownames, height)
        dim_names = None
        if "DimensionNames" in opts:
            dim_names = name_list("table",
                                  opts["DimensionNames"],
                                  "DimensionNames", count=2)
        return MetaTable(names, cols, rownames,
                         dim_names=dim_names)

    def table_builtin(it, a):
        return make_table(list(a))

    _orig_make_timetable = _mr._make_timetable

    def make_timetable(args, var_names=None):
        dim_names = None
        args = list(args)
        for i in range(len(args) - 1):
            key = text_of(args[i])
            if key is not None and key.lower() == "dimensionnames":
                dim_names = name_list(
                    "timetable", args[i + 1], "DimensionNames",
                    count=2)
        t = _orig_make_timetable(args, var_names)
        if dim_names is not None:
            t = as_meta(t, dim_names=dim_names)
            t.time_name = dim_names[0]
        elif isinstance(t, TableArray) \
                and not isinstance(t, MetaTable):
            t = as_meta(t)
        return t

    def timetable_builtin(it, a):
        return make_timetable(list(a))

    def array2table(it, a):
        if not a:
            err("array2table", "T = array2table(A)")
        v = a[0]
        _cols, opts, _idx = parse_table_options(
            "array2table", list(a[1:]),
            {"variablenames": "VariableNames",
             "rownames": "RowNames",
             "dimensionnames": "DimensionNames"})
        if _cols:
            err("array2table",
                "گزینه‌ها 'VariableNames' و 'RowNames' و "
                "'DimensionNames' است")
        if type(v) is np.ndarray:
            arr = v.reshape(_mr._matlab_shape(v.shape))
            if arr.ndim > 2:
                err("array2table", "آرایه دوبعدی باشد")
            cols = [arr[:, j:j + 1].copy()
                    for j in range(arr.shape[1])]
            height = arr.shape[0]
        elif isinstance(v, (StringArray, CategoricalArray,
                            DateTimeArray, DurationArray)):
            cols = [v._spawn([[row[j]] for row in v.data])
                    for j in range(v.shape[1])]
            height = v.shape[0]
        elif isinstance(v, CellArray):
            cols = [CellArray([[row[j]] for row in v.data])
                    for j in range(v.shape[1])]
            height = v.shape[0]
        elif isinstance(v, str):
            cols = [StringArray([[ch]]) for ch in v]
            height = 1
        else:
            err("array2table",
                "ماتریس یا آرایهٔ رشته/categorical/datetime/"
                "duration/سلولی می‌خواهد: T = array2table(A)")
        if "VariableNames" in opts:
            names = name_list("array2table",
                              opts["VariableNames"],
                              "VariableNames", count=len(cols),
                              unique=False)
            check_var_names("array2table", names)
        else:
            names = [f"Var{k + 1}" for k in range(len(cols))]
        rownames = None
        if "RowNames" in opts:
            rownames = check_row_names(
                "array2table",
                name_list("array2table", opts["RowNames"],
                          "RowNames", unique=False), height)
        dim_names = None
        if "DimensionNames" in opts:
            dim_names = name_list("array2table",
                                  opts["DimensionNames"],
                                  "DimensionNames", count=2)
        return MetaTable(names, cols, rownames,
                         dim_names=dim_names)

    def struct2table(it, a):
        if not a or not isinstance(a[0], StructArray):
            err("struct2table",
                "T = struct2table(S) ساختار می‌خواهد")
        s = a[0]
        _cols, opts, _idx = parse_table_options(
            "struct2table", list(a[1:]),
            {"asarray": "AsArray", "rownames": "RowNames",
             "dimensionnames": "DimensionNames"})
        if _cols:
            err("struct2table",
                "گزینه‌ها 'AsArray' و 'RowNames' و "
                "'DimensionNames' است")
        as_array = False
        if "AsArray" in opts:
            flag = opts["AsArray"]
            if type(flag) is not np.ndarray or flag.size != 1:
                err("struct2table", "'AsArray' true/false می‌خواهد")
            as_array = bool(flag.item())
        dim_names = None
        if "DimensionNames" in opts:
            dim_names = name_list("struct2table",
                                  opts["DimensionNames"],
                                  "DimensionNames", count=2)
        if as_array:
            if s.size != 1:
                err("struct2table",
                    "'AsArray',true فقط برای ساختار اسکالر است")
            # documented: each field becomes one variable holding
            # the field value verbatim, in a one-row table
            cols = [_mr._copy_value(s.data[0][0][f])
                    for f in s.fields]
            t = MetaTable(list(s.fields), cols,
                          dim_names=dim_names, height_override=1)
            height = 1
        elif s.size == 1:
            vals = [s.data[0][0][f] for f in s.fields]
            t = make_table(vals, list(s.fields))
            height = t.height
            if dim_names is not None:
                t.dim_names = tuple(dim_names)
        else:
            cols = []
            for f in s.fields:
                values = [d[f] for d in s.flat_column_major()]
                if all(type(v) is np.ndarray and v.size == 1
                       and v.dtype == bool for v in values):
                    cols.append(np.array(
                        [[bool(v.item())] for v in values],
                        dtype=bool))
                elif all(type(v) is np.ndarray and v.size == 1
                       for v in values):
                    cols.append(np.array(
                        [[float(v.item())] for v in values]))
                elif all(isinstance(v, CategoricalArray)
                         and v.size == 1 for v in values) and \
                        all(v.cats == values[0].cats
                            and v.ordinal == values[0].ordinal
                            for v in values):
                    cols.append(as_protected(CategoricalArray(
                        [[v.data[0][0]] for v in values],
                        values[0].cats, values[0].ordinal),
                        getattr(values[0], "protected", None)))
                elif all(isinstance(v, (DateTimeArray,
                                        DurationArray))
                         and v.size == 1
                         and type(v) is type(values[0])
                         for v in values):
                    cols.append(values[0]._spawn(
                        [[v.data[0][0]] for v in values]))
                elif all(text_of(v) is not None
                         or (isinstance(v, StringArray)
                             and v.size == 1) for v in values):
                    cols.append(StringArray(
                        [[text_of(v)] for v in values]))
                else:
                    cols.append(CellArray([[v] for v in values]))
            t = MetaTable(list(s.fields), cols,
                          dim_names=dim_names)
            height = s.size
        if "RowNames" in opts:
            t.rownames = check_row_names(
                "struct2table",
                name_list("struct2table", opts["RowNames"],
                          "RowNames", unique=False), height)
        return t

    def cell2table(it, a):
        dim_names = None
        for i in range(len(a) - 1):
            key = text_of(a[i])
            if key is not None and key.lower() == "dimensionnames":
                dim_names = name_list(
                    "cell2table", a[i + 1], "DimensionNames",
                    count=2)
        t = ORIG["cell2table"](it, a)
        return as_meta(t, dim_names=dim_names) \
            if dim_names is not None else as_meta(t)

    # ------------------------------------------------------ D2 size
    def height_width(name):
        def run(it, a):
            if len(a) != 1:
                err(name, f"h = {name}(A) یک ورودی می‌گیرد")
            v = a[0]
            if isinstance(v, TableArray):
                return np.array([[float(
                    v.height if name == "height" else v.width)]])
            if type(v).__name__ == "TallArray":
                return ORIG[name](it, a)
            try:
                shape = _mr._value_shape(v)
            except Exception:
                err(name, f"{name} روی این مقدار کار نمی‌کند")
            return np.array([[float(
                shape[0] if name == "height" else shape[1])]])
        return run

    def head_tail(name):
        def run(it, a):
            if not a:
                err(name, f"T2 = {name}(T[,k])")
            if type(a[0]).__name__ == "TallArray":
                if len(a) > 1:
                    _check_k(name, a[1])
                return ORIG[name](it, a)
            if not isinstance(a[0], TableArray):
                err(name, "جدول یا timetable می‌خواهد: "
                          f"{name}(T, k)")
            if len(a) > 2:
                err(name, f"{name}(T) یا {name}(T,k) است")
            t = a[0]
            k = _check_k(name, a[1]) if len(a) == 2 else 8
            rows = list(range(min(k, t.height))) \
                if name == "head" else \
                list(range(max(0, t.height - k), t.height))
            return t._like(
                t.names,
                [_mr._slice_column(c, rows) for c in t.cols],
                rows=rows)
        return run

    def _check_k(name, v):
        if type(v) is not np.ndarray or v.size != 1 \
                or v.dtype == bool:
            err(name, "k عدد صحیح نامنفی باشد")
        k = float(v.item())
        if not math.isfinite(k) or k < 0 or k != int(k):
            err(name, "k عدد صحیح نامنفی باشد")
        return int(k)

    # ---------------------------------------------- Properties (D1/D2)
    def properties_struct(t):
        meta = meta_of(t)
        width = t.width
        fields = ["Description", "UserData", "DimensionNames",
                   "VariableNames", "VariableDescriptions",
                   "VariableUnits", "RowNames"]
        desc = meta["var_descriptions"]
        units = meta["var_units"]
        element = {
            "Description": meta["description"] or "",
            "UserData": meta["user_data"]
            if meta["user_data"] is not None
            else np.empty((0, 0)),
            "DimensionNames": CellArray([dim_names_of(t)]),
            "VariableNames": CellArray([list(t.names)]),
            "VariableDescriptions": CellArray(
                [list(desc) if desc is not None
                 and len(desc) == width else [""] * width]),
            "VariableUnits": CellArray(
                [list(units) if units is not None
                 and len(units) == width else [""] * width]),
            "RowNames": CellArray([[r] for r in t.rownames])
            if t.rownames else np.empty((0, 0)),
        }
        if t.is_timetable:
            fields.append("RowTimes")
            element["RowTimes"] = _mr._copy_value(t.rowtimes)
        return StructArray(fields, [[element]])

    _orig_field_value = _mr.Interpreter._field_value

    def field_value(self, base, name):
        if isinstance(base, TableArray) and name == "Properties":
            return properties_struct(base)
        if isinstance(base, StructArray) and name in base.fields \
                and not re.match(r"^[A-Za-z][A-Za-z0-9_]*$", name):
            # summary struct of a variable named 'A B'
            values = [d[name] for d in base.flat_column_major()]
            return values[0] if len(values) == 1 \
                else _mr.MultiOut(values)
        return _orig_field_value(self, base, name)

    _orig_eval_child = _mr.Interpreter.eval_child

    def eval_child(self, node):
        # T.('A B') / T.(nm): the core validates the dynamic name
        # as a struct field before _field_value, so a table
        # variable with a space or leading digit (legal since
        # R2019b) never reaches it.
        if isinstance(node, tuple) and len(node) == 4 \
                and node[0] == "field" and node[3] \
                and isinstance(node[1], tuple) \
                and node[1][0] == "var":
            base = self.env.get(node[1][1])
            if isinstance(base, (TableArray, StructArray)):
                name = text_of(_orig_eval_child(self, node[2]))
                if name is None:
                    err("فیلد پویا", "نام باید رشته باشد")
                if isinstance(base, TableArray) and (
                        name in base.names
                        or name == "Properties"):
                    return field_value(self, base, name)
                if isinstance(base, StructArray) \
                        and name in base.fields:
                    return field_value(self, base, name)
                if isinstance(base, TableArray):
                    err("جدول",
                        f"متغیر {name!r} در جدول نیست؛ متغیرها: "
                        + (", ".join(base.names) or "هیچ"))
        return _orig_eval_child(self, node)

    _orig_assign_path = _mr.Interpreter._assign_path

    def assign_path(self, value, steps, val):
        if isinstance(value, TableArray) and steps:
            step, rest = steps[0], steps[1:]
            name = None
            if step[0] == "field":
                name = step[1]
            elif step[0] == "fielddyn":
                name = text_of(self.eval_child(step[1]))
                if name is None:
                    err("فیلد پویا", "نام باید رشته باشد")
            if name == "Properties":
                if len(rest) != 1 or rest[0][0] not in (
                        "field", "fielddyn"):
                    err("Properties",
                        "یک ویژگی را یکجا بنویس: "
                        "T.Properties.VariableUnits = {'kg'}")
                prop = rest[0][1] if rest[0][0] == "field" \
                    else text_of(self.eval_child(rest[0][1]))
                return set_property(value, prop, val)
            if name is not None and step[0] == "fielddyn":
                return set_variable(self, value, name, rest, val)
            if name is not None and name not in value.names \
                    and not rest:
                # T.NewVar = col: keep metadata (core rebuilds a
                # plain TableArray); scalar broadcast on dot
                # assignment is documented and stays.
                out = _orig_assign_path(self, value, steps, val)
                return as_meta(out, **meta_of(value)) \
                    if isinstance(out, TableArray) else out
        return _orig_assign_path(self, value, steps, val)

    def set_variable(interp, t, name, rest, val):
        if name == "":
            err("جدول", "نام متغیر تهی نمی‌شود")
        names, cols = list(t.names), \
            [_mr._copy_value(c) for c in t.cols]
        if name in names:
            j = names.index(name)
            if rest:
                cols[j] = _orig_assign_path(
                    interp, cols[j], rest, val)
                col, _h = _mr._normalize_table_column(
                    cols[j], t.height, name)
            else:
                col, _h = _mr._normalize_table_column(
                    val, t.height, name)
            cols[j] = col
        else:
            if rest:
                err("جدول",
                    f"متغیر {name!r} در جدول نیست؛ نخست "
                    f"T.('{name}') = col بنویس")
            height = t.height if t.cols or t.rownames else None
            col, _h = _mr._normalize_table_column(
                val, height, name)
            names.append(name)
            cols.append(col)
        return as_meta(
            TableArray(names, cols, t.rownames, t.rowtimes,
                       t.time_name), **meta_of(t))

    def set_property(t, prop, val):
        meta = meta_of(t)
        names, cols, rownames = list(t.names), \
            [_mr._copy_value(c) for c in t.cols], t.rownames
        if prop == "VariableNames":
            names = name_list("Properties", val, "VariableNames",
                              count=t.width, unique=False)
            check_var_names("Properties", names)
        elif prop == "RowNames":
            if isinstance(val, np.ndarray) and val.size == 0:
                rownames = None
            elif isinstance(val, CellArray) and val.size == 0:
                rownames = None
            else:
                rownames = check_row_names(
                    "Properties",
                    name_list("Properties", val, "RowNames",
                              unique=False), t.height)
        elif prop == "DimensionNames":
            dn = name_list("Properties", val, "DimensionNames",
                           count=2)
            meta["dim_names"] = tuple(dn)
            if t.is_timetable:
                return MetaTable(names, cols, rownames,
                                 t.rowtimes, dn[0], **meta)
        elif prop == "Description":
            text = text_of(val)
            if text is None:
                err("Properties", "Description رشته باشد")
            meta["description"] = text
        elif prop in ("VariableDescriptions", "VariableUnits"):
            vals = name_list("Properties", val, prop,
                             count=t.width, unique=False,
                             allow_empty=True)
            meta["var_descriptions" if prop
                 == "VariableDescriptions"
                 else "var_units"] = vals
        elif prop == "UserData":
            meta["user_data"] = _mr._copy_value(val)
        elif prop == "RowTimes" and t.is_timetable:
            err("Properties",
                "RowTimes از این مسیر نوشته نمی‌شود؛ "
                "timetable تازه بساز")
        else:
            err("Properties",
                f"ویژگی {prop!r} نوشتنی نیست؛ VariableNames و "
                "RowNames و DimensionNames و Description و "
                "VariableDescriptions و VariableUnits و "
                "UserData هست")
        return MetaTable(names, cols, rownames, t.rowtimes,
                         t.time_name, **meta)

    # ------------------------------------------------------ D3 summary
    STAT_FIELDS = {
        "nummissing": "NumMissing", "min": "Min",
        "median": "Median", "max": "Max", "mean": "Mean",
        "std": "Std", "var": "Var", "q1": "Q1", "q3": "Q3",
        "mode": "Mode", "range": "Range", "sum": "Sum",
        "numunique": "NumUnique", "nnz": "NNZ",
        "counts": "Counts",
    }

    def parse_statistics(name, value):
        """None = default; else list of lowercase stat names
        (function handles kept as ('handle', fn))."""
        if value is None:
            return None
        if type(value).__name__ == "FunctionHandle":
            return [("handle", value)]
        items = text_items(value)
        if items is not None:
            names = [n.strip().lower() for n in items[1]
                     if n is not None]
        elif isinstance(value, CellArray):
            names = []
            for x in value.flat_column_major():
                if type(x).__name__ == "FunctionHandle":
                    names.append(("handle", x))
                elif text_of(x) is not None:
                    names.append(text_of(x).strip().lower())
                else:
                    err(name, "Statistics نام آماره یا دستگیره باشد")
        else:
            err(name, "Statistics نام آماره یا سلول نام‌ها باشد")
        out = []
        for n in names:
            if isinstance(n, tuple):
                out.append(n)
            elif n == "default":
                return None
            elif n == "none":
                out = []
            elif n == "allstats":
                out.extend(k for k in STAT_FIELDS
                           if k not in out)
            elif n in STAT_FIELDS:
                if n not in out:
                    out.append(n)
            else:
                err(name, f"آمارهٔ {n!r} شناخته نیست؛ گزینه‌ها: "
                          + "، ".join(STAT_FIELDS))
        return out

    def num_stats(values):
        """values: list of floats (NaN = missing)."""
        ok = sorted(v for v in values if not math.isnan(v))
        n = len(ok)
        stats = {"NumMissing": float(len(values) - n)}
        if n:
            mean = sum(ok) / n
            stats.update(
                Min=ok[0], Max=ok[-1], Mean=mean, Sum=sum(ok),
                Median=ok[n // 2] if n % 2
                else (ok[n // 2 - 1] + ok[n // 2]) / 2,
                Range=ok[-1] - ok[0],
                NumUnique=float(len(set(ok))),
                NNZ=float(sum(1 for v in ok if v != 0)),
                Q1=float(np.percentile(ok, 25)),
                Q3=float(np.percentile(ok, 75)))
            var = sum((v - mean) ** 2 for v in ok) / (n - 1) \
                if n > 1 else 0.0
            stats["Var"] = var
            stats["Std"] = math.sqrt(var)
            counts = {}
            for v in ok:
                counts[v] = counts.get(v, 0) + 1
            stats["Mode"] = min(counts,
                                key=lambda v: (-counts[v], v))
        else:
            for k in ("Min", "Median", "Max", "Mean", "Std",
                      "Var", "Q1", "Q3", "Mode", "Range"):
                stats[k] = float("nan")
            stats.update(Sum=0.0, NumUnique=0.0, NNZ=0.0)
        return stats

    def column_summary(col, stats_wanted, interp):
        """(fields, element) for one table variable / array
        column set: stats are row vectors over the columns."""
        shape = _mr._value_shape(col)
        fields = ["Size", "Type"]
        element = {"Size": np.array([list(shape)], dtype=float),
                   "Type": _mr._class_name(col)}
        return fields, element, shape

    def summary_struct_for(col, stats_wanted, interp,
                           description=None, units=None):
        fields, element, shape = column_summary(
            col, stats_wanted, interp)
        if description is not None:
            fields += ["Description", "Units", "Continuity"]
            element["Description"] = description
            element["Units"] = units or ""
            element["Continuity"] = np.empty((0, 0))
        want = stats_wanted  # None = type defaults

        def wanted(stat, default=True):
            return default if want is None else stat in want

        def put(field, value):
            if field not in fields:
                fields.append(field)
            element[field] = value

        def handles():
            if want:
                for w in want:
                    if isinstance(w, tuple):
                        out = interp.call_handle(w[1], [col], 1)
                        put("Custom", out)

        if type(col) is np.ndarray and col.dtype == bool:
            if wanted("nummissing"):
                put("NumMissing",
                    np.zeros((1, shape[1])))
            if wanted("counts"):
                put("True", np.array(
                    [[float(col[:, j].sum())]
                     for j in range(shape[1])]).T
                    if shape[1] else np.empty((1, 0)))
                put("False", np.array(
                    [[float(shape[0] - col[:, j].sum())]
                     for j in range(shape[1])]).T
                    if shape[1] else np.empty((1, 0)))
            if want is not None:
                for stat in ("numunique", "nnz"):
                    if wanted(stat, False):
                        vals = [num_stats(
                            [float(x) for x in col[:, j]])[
                                STAT_FIELDS[stat]]
                            for j in range(shape[1])]
                        put(STAT_FIELDS[stat],
                            np.array([vals], dtype=float))
            handles()
            return StructArray(fields, [[element]])
        if type(col) is np.ndarray:
            per_col = [num_stats([float(x) for x in
                                  np.asarray(col[:, j],
                                             dtype=float)])
                       if not np.iscomplexobj(col) else
                       num_stats([float(abs(x)) for x in
                                  col[:, j]])
                       for j in range(shape[1])]
            for stat in ("nummissing", "min", "median", "max",
                         "mean", "std", "var", "q1", "q3",
                         "mode", "range", "sum", "numunique",
                         "nnz"):
                default = stat in ("nummissing", "min",
                                   "median", "max", "mean",
                                   "std")
                if wanted(stat, default):
                    put(STAT_FIELDS[stat], np.array(
                        [[s[STAT_FIELDS[stat]]
                          for s in per_col]], dtype=float)
                        if shape[1] else np.empty((1, 0)))
            handles()
            return StructArray(fields, [[element]])
        if isinstance(col, CategoricalArray):
            if wanted("counts"):
                put("Categories",
                    CellArray([[c] for c in col.cats]))
                counts = [[float([col.data[i][j]
                                   for i in range(shape[0])]
                                  .count(cat))
                           for j in range(shape[1])]
                          for cat in col.cats]
                put("Counts", np.array(counts, dtype=float)
                    .reshape(len(col.cats), shape[1]))
            if wanted("nummissing"):
                put("NumMissing", np.array(
                    [[float(sum(1 for i in range(shape[0])
                                 if col.data[i][j] is None))]
                     for j in range(shape[1])], dtype=float).T
                    if shape[1] else np.empty((1, 0)))
            if col.ordinal:
                present = [x for x in col.flat_column_major()
                           if x is not None]
                present.sort(key=col.cats.index)
                for stat, pick in (
                        ("min", present[0] if present else None),
                        ("median",
                         present[(len(present) - 1) // 2]
                         if present else None),
                        ("max", present[-1] if present else None)):
                    if wanted(stat):
                        put(STAT_FIELDS[stat], as_protected(
                            CategoricalArray([[pick]], col.cats,
                                             True),
                            getattr(col, "protected", None)))
            handles()
            return StructArray(fields, [[element]])
        if isinstance(col, (DateTimeArray, DurationArray)):
            per_col = [num_stats([float(col.data[i][j])
                                  for i in range(shape[0])])
                       for j in range(shape[1])]
            if wanted("nummissing"):
                put("NumMissing", np.array(
                    [[s["NumMissing"] for s in per_col]],
                    dtype=float) if shape[1]
                    else np.empty((1, 0)))
            for stat in ("min", "median", "max", "mean"):
                if wanted(stat):
                    put(STAT_FIELDS[stat], col._spawn(
                        [[s[STAT_FIELDS[stat]]
                          for s in per_col]]))
            if wanted("std"):
                put("Std", DurationArray(
                    [[s["Std"] for s in per_col]]))
            if want is not None:
                for stat in ("var", "q1", "q3", "mode",
                             "range", "sum", "numunique", "nnz"):
                    if wanted(stat, False) \
                            and not (isinstance(col, DateTimeArray)
                                     and stat in ("var", "sum",
                                                  "nnz")):
                        put(STAT_FIELDS[stat], col._spawn(
                            [[s[STAT_FIELDS[stat]]
                              for s in per_col]])
                            if stat != "nnz" else np.array(
                                [[s["NNZ"] for s in per_col]],
                                dtype=float))
            handles()
            return StructArray(fields, [[element]])
        # string / cell / struct / other variables
        if wanted("nummissing"):
            if isinstance(col, StringArray):
                missing = [float(sum(
                    1 for i in range(shape[0])
                    if col.data[i][j] is None))
                    for j in range(shape[1])]
            elif isinstance(col, CellArray):
                missing = [float(sum(
                    1 for i in range(shape[0])
                    if isinstance(col.data[i][j], np.ndarray)
                    and col.data[i][j].size == 0))
                    for j in range(shape[1])]
            else:
                missing = [0.0] * shape[1]
            put("NumMissing", np.array([missing], dtype=float)
                if shape[1] else np.empty((1, 0)))
        if want is not None and wanted("numunique", False) \
                and isinstance(col, (StringArray, CellArray)):
            vals = []
            for j in range(shape[1]):
                seen = set()
                for i in range(shape[0]):
                    x = col.data[i][j]
                    seen.add(text_of(x) if text_of(x) is not None
                             else repr(x))
                vals.append(float(len(seen)))
            put("NumUnique", np.array([vals], dtype=float))
        handles()
        return StructArray(fields, [[element]])

    def summary_display_table(t):
        lines = ["Variables:"]
        for name, col in zip(t.names, t.cols):
            lines.append(_mr._column_summary(name, col))
        return "\n".join(lines)

    def summary(it, a):
        if not a:
            err("summary", "s = summary(A) یا summary(T)")
        src = a[0]
        rest = list(a[1:])
        dim = None
        if rest and type(rest[0]) is np.ndarray \
                and rest[0].size == 1 \
                and not isinstance(src, TableArray):
            d = float(rest[0].item())
            if d not in (1.0, 2.0):
                err("summary", "dim یک یا دو باشد")
            dim = int(d)
            rest = rest[1:]
        elif rest and text_of(rest[0]) is not None \
                and text_of(rest[0]).strip().lower() == "all" \
                and not isinstance(src, TableArray):
            dim = "all"
            rest = rest[1:]
        opts = {}
        while rest:
            key = text_of(rest.pop(0))
            if key is None or not rest:
                err("summary",
                    "گزینه‌ها جفت نام-مقدارند: "
                    "'Statistics','mean'")
            canon = {"statistics": "Statistics",
                     "datavariables": "DataVariables",
                     "detail": "Detail"}.get(key.strip().lower())
            if canon is None:
                err("summary", f"گزینهٔ {key!r} شناخته نیست")
            if canon in opts:
                err("summary", f"گزینهٔ '{canon}' دوبار آمده است")
            opts[canon] = rest.pop(0)
        stats_wanted = parse_statistics(
            "summary", opts.get("Statistics"))
        if isinstance(src, TableArray):
            if dim is not None:
                err("summary", "dim برای جدول نیست")
            meta = meta_of(src)
            if "DataVariables" in opts:
                idx = _mr._var_indices(
                    src, opts["DataVariables"], "summary")
            else:
                idx = list(range(src.width))
            names = [src.names[j] for j in idx]
            info = {}
            for j in idx:
                desc = meta["var_descriptions"][j] \
                    if meta["var_descriptions"] is not None \
                    and len(meta["var_descriptions"]) == src.width \
                    else ""
                units = meta["var_units"][j] \
                    if meta["var_units"] is not None \
                    and len(meta["var_units"]) == src.width \
                    else ""
                info[src.names[j]] = summary_struct_for(
                    src.cols[j], stats_wanted, it, desc, units)
            it.output.append(summary_display_table(src))
            return StructArray(names, [[info]]) if names \
                else StructArray([], [[{}]])
        if "DataVariables" in opts:
            err("summary", "DataVariables فقط برای جدول است")
        # array form (R2024b): operate along dim, default the
        # first non-singleton dimension
        if isinstance(src, str):
            src = StringArray([[src]])
        shape = _mr._value_shape(src)
        if dim is None:
            dim = 1 if shape[0] != 1 else 2
        if dim == "all" or shape[0] == 1 or shape[1] == 1 \
                or dim == 1:
            col = src
            if dim == "all" and type(src) is np.ndarray:
                col = src.reshape(-1, 1)
            elif dim == "all" and isinstance(
                    src, (StringArray, CategoricalArray,
                          DateTimeArray, DurationArray,
                          CellArray)):
                flat = src.flat_column_major()
                col = type(src)([[x] for x in flat]) \
                    if not isinstance(src, CategoricalArray) \
                    else as_protected(CategoricalArray(
                        [[x] for x in flat], src.cats,
                        src.ordinal),
                        getattr(src, "protected", None))
            result = summary_struct_for(col, stats_wanted, it)
            if dim == 2 and shape[0] == 1:
                result = transpose_summary(result)
        else:
            # dim == 2 on a matrix: stats per row, as columns
            if type(src) is np.ndarray:
                col = src.T.copy()
            elif isinstance(src, (StringArray, CategoricalArray,
                                  DateTimeArray, DurationArray,
                                  CellArray)):
                rows = [[src.data[i][j] for i in range(shape[0])]
                        for j in range(shape[1])]
                col = type(src)(rows) \
                    if not isinstance(src, CategoricalArray) \
                    else as_protected(CategoricalArray(
                        rows, src.cats, src.ordinal),
                        getattr(src, "protected", None))
            else:
                err("summary", "این نوع آرایه پشتیبانی نمی‌شود")
            result = transpose_summary(
                summary_struct_for(col, stats_wanted, it))
            # Size stays the input size
            result.data[0][0]["Size"] = np.array(
                [list(shape)], dtype=float)
        it.output.append(
            f"{shape[0]}x{shape[1]} {_mr._class_name(src)}")
        return result

    def transpose_summary(s):
        element = dict(s.data[0][0])
        for k, v in list(element.items()):
            if type(v) is np.ndarray and v.ndim == 2 \
                    and k != "Size":
                element[k] = v.T.copy()
            elif isinstance(v, (DateTimeArray, DurationArray)):
                element[k] = v._spawn(
                    [[row[0]] for row in
                     [[v.data[0][j]] for j in range(v.shape[1])]])
        return StructArray(s.fields, [[element]])

    # ------------------------------------------------------ D4 joins
    def var_spec(name, t, spec, what):
        """Variable selector -> list of column indices."""
        if type(spec).__name__ == "FunctionHandle":
            err(name, f"{what} با دستگیرهٔ تابع پشتیبانی نمی‌شود")
        return _mr._var_indices(t, spec, name)

    def key_values(name, t, idx):
        """Per-row key tuples + sort keys for key columns idx.
        Missing key components make the row unmatchable."""
        cols = []
        for j in idx:
            col = t.cols[j]
            if _mr._value_shape(col)[1] != 1:
                err(name, "متغیر کلید یک ستون داشته باشد")
            cols.append(col)
        rows, sorts = [], []
        for i in range(t.height):
            vals, svals, missing = [], [], False
            for col in cols:
                v, sv, miss = key_cell(name, col, i)
                vals.append(v)
                svals.append(sv)
                missing = missing or miss
            rows.append(None if missing else tuple(vals))
            sorts.append(tuple(svals))
        return rows, sorts

    def key_cell(name, col, i):
        if type(col) is np.ndarray:
            x = col[i, 0]
            if col.dtype == bool:
                return ("log", bool(x)), (0, float(x)), False
            x = float(x)
            return ("num", x), (1 if math.isnan(x) else 0, x), \
                math.isnan(x)
        if isinstance(col, CategoricalArray):
            x = col.data[i][0]
            rank = col.cats.index(x) if x in col.cats else -1
            return ("cat", x), (1 if x is None else 0, rank), \
                x is None
        if isinstance(col, StringArray):
            x = col.data[i][0]
            return ("txt", x), (1 if x is None else 0, x or ""), \
                x is None
        if isinstance(col, CellArray):
            x = text_of(col.data[i][0])
            if x is None:
                err(name, "متغیر کلید سلولی فقط متن بگیرد")
            return ("txt", x), (0, x), False
        if isinstance(col, (DateTimeArray, DurationArray)):
            x = float(col.data[i][0])
            kind = "dt" if isinstance(col, DateTimeArray) else "du"
            return (kind, x), (1 if math.isnan(x) else 0, x), \
                math.isnan(x)
        err(name, "متغیر کلید عددی/متنی/categorical/datetime باشد")

    def key_kinds(name, t, idx):
        kinds = []
        for j in idx:
            col = t.cols[j]
            if type(col) is np.ndarray:
                kinds.append("log" if col.dtype == bool else "num")
            elif isinstance(col, CategoricalArray):
                kinds.append("cat")
            elif isinstance(col, (StringArray, CellArray)):
                kinds.append("txt")
            elif isinstance(col, DateTimeArray):
                kinds.append("dt")
            elif isinstance(col, DurationArray):
                kinds.append("du")
            else:
                err(name, "متغیر کلید از نوع پشتیبانی‌نشده است")
        return kinds

    def fill_column(col, rows):
        """Column rebuilt for output rows: rows are source row
        indices or None (missing fill)."""
        if type(col) is np.ndarray:
            if col.dtype == bool:
                out = np.zeros((len(rows), col.shape[1]),
                               dtype=bool)
            elif np.iscomplexobj(col):
                out = np.full((len(rows), col.shape[1]),
                              np.nan + 0j)
            elif col.dtype.kind in "iu":
                out = np.zeros((len(rows), col.shape[1]),
                               dtype=col.dtype)
            else:
                out = np.full((len(rows), col.shape[1]), np.nan)
            for r, i in enumerate(rows):
                if i is not None:
                    out[r] = col[i]
            return out
        if isinstance(col, CategoricalArray):
            return as_protected(CategoricalArray(
                [list(col.data[i]) if i is not None
                 else [None] * col.shape[1] for i in rows],
                col.cats, col.ordinal),
                getattr(col, "protected", None))
        if isinstance(col, StringArray):
            return StringArray(
                [list(col.data[i]) if i is not None
                 else [None] * col.shape[1] for i in rows])
        if isinstance(col, (DateTimeArray, DurationArray)):
            return col._spawn(
                [list(col.data[i]) if i is not None
                 else [float("nan")] * col.shape[1]
                 for i in rows])
        if isinstance(col, CellArray):
            return CellArray(
                [list(col.data[i]) if i is not None
                 else [np.empty((0, 0))] * col.shape[1]
                 for i in rows])
        if isinstance(col, StructArray):
            return StructArray(col.fields, [
                list(col.data[i]) if i is not None
                else [{f: np.empty((0, 0)) for f in col.fields}]
                * col.shape[1] for i in rows])
        err("join", "این نوع متغیر در اتصال پشتیبانی نمی‌شود")

    def join_tables(name, outer):
        def run(it, a):
            if len(a) < 2 or not isinstance(a[0], TableArray) \
                    or not isinstance(a[1], TableArray):
                err(name, f"T = {name}(Tleft,Tright) دو جدول "
                          "می‌خواهد")
            left, right = a[0], a[1]
            allowed = {"keys": "Keys", "leftkeys": "LeftKeys",
                       "rightkeys": "RightKeys",
                       "leftvariables": "LeftVariables",
                       "rightvariables": "RightVariables",
                       "sortkeys": "SortKeys"}
            if outer:
                allowed.update({"type": "Type",
                                "mergekeys": "MergeKeys"})
            opts = {}
            rest = list(a[2:])
            while rest:
                key = text_of(rest.pop(0))
                if key is None or not rest:
                    err(name, "گزینه‌ها جفت نام-مقدارند")
                canon = allowed.get(key.strip().lower())
                if canon is None:
                    err(name, f"گزینهٔ {key!r} شناخته نیست؛ "
                              "گزینه‌ها: "
                              + "، ".join(allowed.values()))
                if canon in opts:
                    err(name, f"گزینهٔ '{canon}' دوبار آمده است")
                opts[canon] = rest.pop(0)
            join_type = "full" if outer else "inner"
            if "Type" in opts:
                join_type = (text_of(opts["Type"]) or "") \
                    .strip().lower()
                if join_type not in ("full", "left", "right"):
                    err(name, "'Type' یکی از 'full' و 'left' و "
                              "'right' است")
            merge_keys = False
            if "MergeKeys" in opts:
                flag = opts["MergeKeys"]
                if type(flag) is not np.ndarray or flag.size != 1:
                    err(name, "'MergeKeys' true/false می‌خواهد")
                merge_keys = bool(flag.item())
            sort_keys = True
            if "SortKeys" in opts:
                flag = opts["SortKeys"]
                if type(flag) is not np.ndarray or flag.size != 1:
                    err(name, "'SortKeys' true/false می‌خواهد")
                sort_keys = bool(flag.item())
            both_tt = left.is_timetable and right.is_timetable
            time_keys = both_tt and not any(
                k in opts for k in ("Keys", "LeftKeys",
                                    "RightKeys"))
            if time_keys:
                lkeys = rkeys = []
                lrows = [(("dt", float(r[0])),)
                         for r in left.rowtimes.data]
                rrows = [(("dt", float(r[0])),)
                         for r in right.rowtimes.data]
                lsort = [((0, float(r[0])),)
                         for r in left.rowtimes.data]
                rsort = [((0, float(r[0])),)
                         for r in right.rowtimes.data]
            else:
                if "Keys" in opts and ("LeftKeys" in opts
                                       or "RightKeys" in opts):
                    err(name, "'Keys' با 'LeftKeys'/'RightKeys' "
                              "با هم نمی‌آید")
                if ("LeftKeys" in opts) != ("RightKeys" in opts):
                    err(name, "'LeftKeys' و 'RightKeys' با هم "
                              "بیایند")
                if "Keys" in opts:
                    lkeys = var_spec(name, left, opts["Keys"],
                                     "Keys")
                    rkeys = []
                    for j in lkeys:
                        nm = left.names[j]
                        if nm not in right.names:
                            err(name, f"متغیر کلید {nm!r} در جدول "
                                      "راست نیست")
                        rkeys.append(right.names.index(nm))
                elif "LeftKeys" in opts:
                    lkeys = var_spec(name, left,
                                     opts["LeftKeys"], "LeftKeys")
                    rkeys = var_spec(name, right,
                                     opts["RightKeys"],
                                     "RightKeys")
                    if len(lkeys) != len(rkeys):
                        err(name, "شمار LeftKeys و RightKeys "
                                  "یکی باشد")
                else:
                    lkeys = [j for j, nm in enumerate(left.names)
                             if nm in right.names]
                    rkeys = [right.names.index(left.names[j])
                             for j in lkeys]
                    if not lkeys:
                        err(name, "متغیر مشترک برای کلید نیست؛ "
                                  "'Keys' یا 'LeftKeys'/'RightKeys' "
                                  "صریح بده")
                lk, rk = key_kinds(name, left, lkeys), \
                    key_kinds(name, right, rkeys)
                for x, y in zip(lk, rk):
                    if x != y and {x, y} != {"num", "log"}:
                        err(name, "متغیرهای کلید دو طرف هم‌نوع "
                                  "باشند")
                    if x == "cat" and y == "cat":
                        lc = left.cols[lkeys[lk.index(x)]]
                        rc = right.cols[rkeys[rk.index(y)]]
                        if lc.ordinal or rc.ordinal:
                            if lc.cats != rc.cats \
                                    or lc.ordinal != rc.ordinal:
                                err(name, "کلید categorical "
                                          "ترتیبی باید رده‌های "
                                          "یکسان داشته باشد")
                lrows, lsort = key_values(name, left, lkeys)
                rrows, rsort = key_values(name, right, rkeys)
                # numeric/logical keys compare by value
                def norm(rows):
                    return [None if r is None else tuple(
                        ("num", float(v[1])) if v[0] in
                        ("num", "log") else v for v in r)
                        for r in rows]
                lrows, rrows = norm(lrows), norm(rrows)
            right_index = {}
            for j, r in enumerate(rrows):
                if r is not None:
                    right_index.setdefault(r, []).append(j)
            pairs, matched_right = [], set()
            for i, r in enumerate(lrows):
                js = right_index.get(r, []) if r is not None \
                    else []
                if js:
                    for j in js:
                        pairs.append((i, j))
                        matched_right.add(j)
                elif join_type in ("full", "left"):
                    pairs.append((i, None))
            if join_type in ("full", "right"):
                for j in range(right.height):
                    if j not in matched_right:
                        pairs.append((None, j))
            if sort_keys:
                def pair_key(p):
                    i, j = p
                    s = lsort[i] if i is not None else rsort[j]
                    return (s, i if i is not None else 1 << 30,
                            j if j is not None else 1 << 30)
                pairs.sort(key=pair_key)
            lsel = var_spec(name, left, opts["LeftVariables"],
                            "LeftVariables") \
                if "LeftVariables" in opts \
                else list(range(left.width))
            rsel = var_spec(name, right, opts["RightVariables"],
                            "RightVariables") \
                if "RightVariables" in opts \
                else list(range(right.width))
            merged = merge_keys or not outer or time_keys
            out_names, out_cols = [], []

            def add_col(nm, col, rows):
                out_names.append(nm)
                out_cols.append(fill_column(col, rows))

            lrows_idx = [i for i, _j in pairs]
            rrows_idx = [j for _i, j in pairs]
            if merged and not time_keys:
                for lj, rj in zip(lkeys, rkeys):
                    rows = [i if i is not None else None
                            for i, _j in pairs]
                    col = fill_column(left.cols[lj], rows)
                    # unmatched left rows take the right key
                    rcol = fill_column(right.cols[rj], rrows_idx)
                    col = coalesce(col, rcol, lrows_idx)
                    out_names.append(left.names[lj])
                    out_cols.append(col)
                lrest = [j for j in lsel if j not in lkeys]
                rrest = [j for j in rsel if j not in rkeys]
            else:
                lrest, rrest = lsel, rsel
            lnames = {left.names[j] for j in lrest}
            rnames = {right.names[j] for j in rrest}
            clash = lnames & rnames
            for j in lrest:
                nm = left.names[j]
                add_col(nm + "_Tleft" if nm in clash else nm,
                        left.cols[j], lrows_idx)
            for j in rrest:
                nm = right.names[j]
                add_col(nm + "_Tright" if nm in clash else nm,
                        right.cols[j], rrows_idx)
            check_var_names(name, out_names)
            rowtimes = None
            if time_keys:
                times = []
                for i, j in pairs:
                    src = left.rowtimes if i is not None \
                        else right.rowtimes
                    times.append([src.data[i if i is not None
                                            else j][0]])
                rowtimes = left.rowtimes._spawn(times)
            out = MetaTable(out_names, out_cols, None, rowtimes,
                            left.time_name)
            ileft = np.array(
                [[float(i + 1) if i is not None else 0.0]
                 for i, _j in pairs]).reshape(-1, 1)
            iright = np.array(
                [[float(j + 1) if j is not None else 0.0]
                 for _i, j in pairs]).reshape(-1, 1)
            return multi_out(it, [out, ileft, iright])
        return run

    def coalesce(lcol, rcol, lrows_idx):
        """Merged key column: left values, right where the left
        row is absent."""
        if type(lcol) is np.ndarray:
            out = lcol.astype(float) \
                if lcol.dtype != bool else lcol.copy()
            for r, i in enumerate(lrows_idx):
                if i is None:
                    out[r] = rcol[r]
            return out
        if isinstance(lcol, CategoricalArray):
            rows = [list(lcol.data[r]) if i is not None
                    else list(rcol.data[r])
                    for r, i in enumerate(lrows_idx)]
            cats = list(lcol.cats)
            for c in rcol.cats:
                if c not in cats:
                    cats.append(c)
            return as_protected(CategoricalArray(
                rows, cats, lcol.ordinal),
                getattr(lcol, "protected", None))
        if isinstance(lcol, (StringArray, DateTimeArray,
                             DurationArray, CellArray)):
            rows = [list(lcol.data[r]) if i is not None
                    else list(rcol.data[r])
                    for r, i in enumerate(lrows_idx)]
            return type(lcol)(rows) \
                if not isinstance(lcol, (DateTimeArray,
                                         DurationArray)) \
                else lcol._spawn(rows)
        return lcol

    # ------------------------------------------- D5 group/findgroups
    GROUP_METHODS = ("zscore", "norm", "meancenter", "rescale",
                     "meanfill", "linearfill")

    def transform_values(method, v):
        v = np.asarray(v, dtype=float)
        out = v.copy()
        ok = ~np.isnan(v)
        if method == "meanfill":
            if ok.any():
                out[~ok] = np.mean(v[ok])
            return out
        if method == "linearfill":
            if ok.sum() == 1:
                out[:] = v[ok][0]
            elif ok.sum() > 1:
                pos = np.arange(v.size)
                out = np.interp(pos, pos[ok], v[ok])
                lo, hi = pos[ok][0], pos[ok][-1]
                if lo > 0:
                    slope = (v[ok][1] - v[ok][0]) / \
                        (pos[ok][1] - lo)
                    out[:lo] = v[ok][0] + slope * (pos[:lo] - lo)
                if hi < v.size - 1:
                    slope = (v[ok][-1] - v[ok][-2]) / \
                        (hi - pos[ok][-2])
                    out[hi + 1:] = v[ok][-1] + slope * \
                        (pos[hi + 1:] - hi)
            return out
        if not ok.any():
            return out
        if method == "meancenter":
            out[ok] = v[ok] - np.mean(v[ok])
        elif method == "zscore":
            sd = np.std(v[ok], ddof=1) if ok.sum() > 1 else 0.0
            out[ok] = (v[ok] - np.mean(v[ok])) / sd \
                if sd > 0 else np.nan
        elif method == "norm":
            nrm = np.sqrt(np.sum(v[ok] ** 2))
            out[ok] = v[ok] / nrm if nrm > 0 else v[ok]
        elif method == "rescale":
            lo, hi = np.min(v[ok]), np.max(v[ok])
            out[ok] = (v[ok] - lo) / (hi - lo) \
                if hi > lo else 0.0
        return out

    def group_keys_of(t, idx):
        """Row group keys for table columns idx; missing values
        form one group (as in step 185/241)."""
        keys = []
        for i in range(t.height):
            parts = []
            for j in idx:
                col = t.cols[j]
                if type(col) is np.ndarray:
                    if col.shape[1] != 1:
                        err("grouptransform",
                            "متغیر گروه‌بندی یک ستون داشته باشد")
                    x = col[i, 0]
                    parts.append(("missing",) if col.dtype != bool
                                 and math.isnan(float(x))
                                 else ("num", float(x)))
                elif isinstance(col, CategoricalArray):
                    x = col.data[i][0]
                    parts.append(("missing",) if x is None
                                 else ("cat", x))
                elif isinstance(col, StringArray):
                    x = col.data[i][0]
                    parts.append(("missing",) if x is None
                                 else ("txt", x))
                elif isinstance(col, CellArray):
                    x = text_of(col.data[i][0])
                    if x is None:
                        err("grouptransform",
                            "متغیر گروه‌بندی سلولی فقط متن بگیرد")
                    parts.append(("txt", x))
                elif isinstance(col, (DateTimeArray,
                                      DurationArray)):
                    x = float(col.data[i][0])
                    parts.append(("missing",) if math.isnan(x)
                                 else ("num", x))
                else:
                    err("grouptransform",
                        "متغیر گروه‌بندی از نوع پشتیبانی‌نشده است")
            keys.append(tuple(parts))
        return keys

    # غلام (گام ۱۴۶۶، X30/X31): groupbins جدولی و گزینندهٔ
    # دستگیرهٔ تابع؛ منطق بازه همان صورت آرایه‌ای گام ۲۴۱/۱۴۶۴
    # است و متغیر بازهٔ واحد وقت با نام <unit>_<var> افزوده
    # می‌شود (مثال سند: dayname_timeStamps)
    GT_TIME_UNITS = ("second", "minute", "hour", "day", "week",
                     "month", "quarter", "year", "decade",
                     "century", "secondofminute", "minuteofhour",
                     "hourofday", "dayofweek", "dayname",
                     "dayofmonth", "dayofyear", "weekofmonth",
                     "weekofyear", "monthname", "monthofyear",
                     "quarterofyear")
    _GT_FIXED_DAYS = {"second": 1.0 / 86400,
                      "minute": 1.0 / 1440, "hour": 1.0 / 24,
                      "day": 1.0, "week": 7.0}
    _GT_DAY_NAMES = ("Sunday", "Monday", "Tuesday",
                     "Wednesday", "Thursday", "Friday",
                     "Saturday")
    _GT_MONTH_NAMES = ("January", "February", "March", "April",
                       "May", "June", "July", "August",
                       "September", "October", "November",
                       "December")

    def gt_resolve_vars(it, t, spec, what):
        # غلام (X31): دستگیره روی هر متغیر جدول ارزیابی می‌شود
        if type(spec).__name__ == "FunctionHandle":
            out = []
            for j in range(t.width):
                got = it.call_handle(spec, [t.cols[j]], 1)
                if type(got) is np.ndarray and got.size == 1:
                    keep = bool(got.ravel()[0])
                elif isinstance(got, bool):
                    keep = got
                else:
                    err("grouptransform",
                        f"{what} دستگیره‌ای مقدار منطقی اسکالر "
                        "برمی‌گرداند")
                if keep:
                    out.append(j)
            return out
        return var_spec("grouptransform", t, spec, what)

    def gt_time_bin_key(x, unit, is_datetime):
        if unit in _GT_FIXED_DAYS and unit != "week":
            scale = 1.0 / _GT_FIXED_DAYS[unit]
            return math.floor(x * scale + 1e-9) / scale
        if unit == "week":
            # غلام (گام ۱۴۶۸): سند week را فقط datetime
            # می‌دهد و year را برای هر دو؛ مثل ۱۸۹/۲۴۱
            if not is_datetime:
                err("grouptransform",
                    "دسته‌بندی duration با 'week' در سند "
                    "نیست؛ 'second' تا 'day' و 'year' هست")
            when = _mr._from_datenum(math.floor(x))
            return math.floor(x) - (when.weekday() + 1) % 7
        if unit == "year" and not is_datetime:
            width = 365.2425        # years(1) in days
            return math.floor(x / width + 1e-9) * width
        if not is_datetime:
            err("grouptransform",
                f"دسته‌بندی duration با '{unit}' در سند "
                "نیست؛ 'second' تا 'day' و 'year' هست")
        when = _mr._from_datenum(x)
        if unit in ("month", "quarter", "year", "decade",
                    "century"):
            import datetime as _dtmod
            if unit == "month":
                start = _dtmod.datetime(when.year, when.month, 1)
            elif unit == "quarter":
                start = _dtmod.datetime(
                    when.year, 3 * ((when.month - 1) // 3) + 1, 1)
            elif unit == "year":
                start = _dtmod.datetime(when.year, 1, 1)
            elif unit == "decade":
                start = _dtmod.datetime(
                    when.year - when.year % 10, 1, 1)
            else:
                start = _dtmod.datetime(
                    when.year - when.year % 100, 1, 1)
            return _mr._datenum_of(start)
        if unit == "secondofminute":
            return when.second
        if unit == "minuteofhour":
            return when.minute
        if unit == "hourofday":
            return when.hour
        if unit == "dayofweek":
            return (when.weekday() + 1) % 7 + 1
        if unit == "dayname":
            return _GT_DAY_NAMES[(when.weekday() + 1) % 7]
        if unit == "dayofmonth":
            return when.day
        if unit == "dayofyear":
            return when.timetuple().tm_yday
        if unit == "weekofmonth":
            return (when.day - 1) // 7 + 1
        if unit == "weekofyear":
            return int(when.strftime("%U")) + 1
        if unit == "monthname":
            return _GT_MONTH_NAMES[when.month - 1]
        if unit == "monthofyear":
            return when.month
        if unit == "quarterofyear":
            return (when.month - 1) // 3 + 1
        err("grouptransform",
            f"groupbins زمانی '{unit}' شناخته نیست")

    def gt_edge_keys(vals, edges, incl):
        keys = []
        for v in vals:
            idx = None
            if v is not None and not math.isnan(v):
                if incl == "left":
                    if edges[0] <= v < edges[-1]:
                        idx = int(np.searchsorted(
                            edges, v, side="right")) - 1
                    elif v == edges[-1]:
                        idx = len(edges) - 2
                else:
                    if edges[0] < v <= edges[-1]:
                        idx = int(np.searchsorted(
                            edges, v, side="left")) - 1
                    elif v == edges[0]:
                        idx = 0
            keys.append(("missing",) if idx is None
                        else ("bin", idx))
        return keys

    def gt_bin_keys(t, j, bins, incl):
        """(keys, bin_name, bin_col) for one grouping variable;
        bin_name/bin_col only for time-unit schemes, whose bin
        variable the reference appends to the output table."""
        col = t.cols[j]
        text = text_of(bins)
        if text is not None:
            unit = text.strip().lower()
            if unit == "none":
                return [k[0] for k in group_keys_of(t, [j])], \
                    None, None
            if unit not in GT_TIME_UNITS:
                err("grouptransform",
                    "groupbins یکی از 'none'، واحد وقت، لبه‌ها، "
                    "شمار بازه یا پهنای زمانی است")
            if not isinstance(col, (DateTimeArray,
                                    DurationArray)):
                err("grouptransform",
                    "groupbins زمانی (واحد وقت) فقط بر متغیر "
                    "گروه‌بندی datetime/duration می‌نشیند")
            is_dt = isinstance(col, DateTimeArray)
            raw = [float(col.data[i][0])
                   for i in range(t.height)]
            vals = [None if math.isnan(x) else
                    gt_time_bin_key(x, unit, is_dt) for x in raw]
            keys = [("missing",) if v is None else ("bin", v)
                    for v in vals]
            if any(isinstance(v, str) for v in vals):
                order = _GT_DAY_NAMES if unit == "dayname" \
                    else _GT_MONTH_NAMES
                cats = [c for c in order if c in vals]
                bin_col = CategoricalArray(
                    [[v] for v in vals], cats, False)
            elif vals and all(isinstance(v, int) for v in vals
                              if v is not None):
                bin_col = np.array(
                    [[np.nan if v is None else float(v)]
                     for v in vals], dtype=float)
            else:
                bin_col = col._spawn(
                    [[np.nan if v is None else v]
                     for v in vals])
            return keys, f"{unit}_{t.names[j]}", bin_col
        if isinstance(bins, _mr.CalendarDurationArray):
            if bins.size != 1 or not isinstance(
                    col, DateTimeArray):
                err("grouptransform",
                    "پهنای calendarDuration اسکالر فقط بر متغیر "
                    "datetime می‌نشیند")
            months, days, secs = bins.data[0][0]
            raw = [float(col.data[i][0])
                   for i in range(t.height)]
            if months and not days and not secs:
                if months < 0:
                    err("grouptransform",
                        "پهنای groupbins مثبت است")
                vals = []
                for x in raw:
                    if math.isnan(x):
                        vals.append(None)
                        continue
                    when = _mr._from_datenum(x)
                    total = when.year * 12 + when.month - 1
                    total -= total % months
                    year, month = divmod(total, 12)
                    import datetime as _dtmod
                    vals.append(_mr._datenum_of(_dtmod.datetime(
                        year, month + 1, 1)))
            elif not months and (days or secs):
                width = days + secs / 86400.0
                if not width > 0:
                    err("grouptransform",
                        "پهنای groupbins مثبت است")
                vals = [None if math.isnan(x) else
                        math.floor(x / width + 1e-9) * width
                        for x in raw]
            else:
                err("grouptransform",
                    "پهنای calendarDuration آمیخته پشتیبانی "
                    "نمی‌شود؛ ماه خالص یا روز/ثانیهٔ خالص بده")
            return [("missing",) if v is None else ("bin", v)
                    for v in vals], None, None
        if isinstance(bins, (DateTimeArray, DurationArray)):
            if not isinstance(col, (DateTimeArray,
                                    DurationArray)):
                err("grouptransform",
                    "groupbins زمانی فقط بر متغیر گروه‌بندی "
                    "datetime/duration می‌نشیند")
            raw = [float(col.data[i][0])
                   for i in range(t.height)]
            edges = [float(row[0]) for row in bins.data]
            if isinstance(bins, DurationArray) \
                    and len(edges) == 1:
                width = edges[0]
                if not width > 0:
                    err("grouptransform",
                        "پهنای groupbins مثبت است")
                vals = [None if math.isnan(x) else
                        math.floor(x / width + 1e-9) * width
                        for x in raw]
                return [("missing",) if v is None
                        else ("bin", v) for v in vals], \
                    None, None
            if len(edges) < 2 or any(
                    math.isnan(e) for e in edges) or any(
                    edges[k + 1] <= edges[k]
                    for k in range(len(edges) - 1)):
                err("grouptransform",
                    "لبه‌های groupbins صعودیِ اکید و دست‌کم "
                    "دو تایند")
            return gt_edge_keys(raw, edges, incl), None, None
        if type(bins) is np.ndarray and \
                bins.dtype.kind in "biuf" and bins.size >= 1:
            if type(col) is not np.ndarray or \
                    col.dtype == bool or col.shape[1] != 1:
                err("grouptransform",
                    "groupbins عددی فقط بر متغیر گروه‌بندی "
                    "عددی یک‌ستونی می‌نشیند")
            raw = [float(col[i, 0]) for i in range(t.height)]
            a = bins.astype(float)
            if a.size == 1:
                nb = float(a.ravel()[0])
                if not np.isfinite(nb) or nb < 1 \
                        or nb != int(nb):
                    err("grouptransform",
                        "شمار بازه‌های groupbins عدد صحیح "
                        "مثبت است")
                finite = [x for x in raw if math.isfinite(x)]
                if not finite:
                    err("grouptransform",
                        "متغیر گروه‌بندی مقدار متناهی ندارد")
                lo, hi = min(finite), max(finite)
                edges = np.linspace(lo - 0.5, hi + 0.5,
                                    int(nb) + 1) if lo == hi \
                    else np.linspace(lo, hi, int(nb) + 1)
            else:
                edges = a.ravel()
                if edges.size < 2 or np.isnan(edges).any() \
                        or not bool(np.all(np.diff(edges) > 0)):
                    err("grouptransform",
                        "لبه‌های groupbins صعودیِ اکید و "
                        "دست‌کم دو تایند")
            return gt_edge_keys(raw, list(edges), incl), \
                None, None
        err("grouptransform",
            "groupbins یکی از 'none'، واحد وقت، لبه‌ها، شمار "
            "بازه یا پهنای زمانی است")

    def grouptransform_table(it, a):
        t = a[0]
        if len(a) < 3:
            err("grouptransform",
                "G = grouptransform(T,groupvars,method"
                "[,datavars])")
        gidx = gt_resolve_vars(it, t, a[1], "groupvars")
        rest = list(a[2:])
        bins = None
        head = rest[0]
        head_text = text_of(head)
        if type(head).__name__ != "FunctionHandle" and not (
                head_text is not None
                and head_text.strip().lower() in GROUP_METHODS):
            # غلام (X30): صورت groupbins جدولی؛ method پس از
            # طرح بازه‌بندی می‌آید
            if len(rest) < 2:
                err("grouptransform",
                    "method لازم است: grouptransform(T, "
                    "groupvars, groupbins, method)")
            bins = rest.pop(0)
        method = rest.pop(0)
        mtext = text_of(method)
        is_handle = type(method).__name__ == "FunctionHandle"
        if not is_handle and (mtext is None
                              or mtext.strip().lower()
                              not in GROUP_METHODS):
            err("grouptransform",
                "method یکی از 'zscore' و 'norm' و 'meancenter' "
                "و 'rescale' و 'meanfill' و 'linearfill' یا "
                "دستگیرهٔ تابع است؛ 'mean' روش groupsummary "
                "است، برای میانگین گروهی @mean بده")
        method_name = mtext.strip().lower() if mtext else None
        didx = None
        replace = True
        incl = "left"
        while rest:
            key = text_of(rest[0])
            if key is not None and key.strip().lower() \
                    in ("replacevalues", "includededge"):
                if len(rest) < 2:
                    err("grouptransform",
                        f"'{key}' مقدار می‌خواهد")
                if key.strip().lower() == "replacevalues":
                    flag = rest[1]
                    if type(flag) is not np.ndarray \
                            or flag.size != 1:
                        err("grouptransform",
                            "'ReplaceValues' true/false "
                            "می‌خواهد")
                    replace = bool(flag.item())
                else:
                    if bins is None:
                        err("grouptransform",
                            "'IncludedEdge' فقط با groupbins "
                            "می‌آید")
                    edge = text_of(rest[1])
                    if edge is None or edge.strip().lower() \
                            not in ("left", "right"):
                        err("grouptransform",
                            "'IncludedEdge' یکی از 'left' و "
                            "'right' است")
                    incl = edge.strip().lower()
                rest = rest[2:]
            elif didx is None:
                didx = gt_resolve_vars(it, t, rest[0],
                                       "datavars")
                rest = rest[1:]
            else:
                err("grouptransform",
                    "ورودی اضافه است: grouptransform(T,"
                    "groupvars,method,datavars,"
                    "'ReplaceValues',tf)")
        if didx is None:
            didx = [j for j in range(t.width) if j not in gidx]
        bin_vars = []
        if bins is None:
            keys = group_keys_of(t, gidx)
        else:
            if isinstance(bins, CellArray):
                schemes = bins.flat_column_major()
                if len(schemes) != len(gidx):
                    err("grouptransform",
                        "groupbins سلولی به شمار متغیرهای "
                        "گروه‌بندی عنصر می‌خواهد")
            else:
                schemes = [bins] * len(gidx)
            per_var = []
            for j, scheme in zip(gidx, schemes):
                vkeys, bin_name, bin_col = gt_bin_keys(
                    t, j, scheme, incl)
                per_var.append(vkeys)
                if bin_name is not None:
                    bin_vars.append((bin_name, bin_col))
            keys = [tuple(per_var[k][i]
                          for k in range(len(gidx)))
                    for i in range(t.height)]
        groups = {}
        for i, k in enumerate(keys):
            groups.setdefault(k, []).append(i)
        new_cols = {}
        for j in didx:
            col = t.cols[j]
            if is_handle:
                if type(col) is np.ndarray:
                    out = np.empty((t.height, col.shape[1]),
                                   dtype=float)
                    for idx in groups.values():
                        part = np.asarray(col[idx, :],
                                          dtype=float)
                        got = it.call_handle(method, [part], 1)
                        if type(got) is not np.ndarray \
                                or got.ndim != 2 \
                                or got.shape[1] != col.shape[1] \
                                or got.shape[0] not in (1,
                                                        len(idx)):
                            err("grouptransform",
                                "دستگیره آرایه‌ای با بُعد نخست "
                                "1 یا برابر اندازهٔ گروه و "
                                "هم‌عرض متغیر برمی‌گرداند")
                        out[idx, :] = np.repeat(
                            got, len(idx), axis=0) \
                            if got.shape[0] == 1 else got
                    new_cols[j] = out
                else:
                    out_rows = [None] * t.height
                    for idx in groups.values():
                        part = _mr._slice_column(col, idx)
                        got = it.call_handle(method, [part], 1)
                        if _mr._value_shape(got)[0] == 1 \
                                and len(idx) > 1:
                            got = _mr._slice_column(
                                got, [0] * len(idx)) \
                                if not isinstance(
                                    got, np.ndarray) else \
                                np.repeat(got, len(idx), axis=0)
                        if _mr._value_shape(got)[0] != len(idx):
                            err("grouptransform",
                                "دستگیره خروجی هم‌ارتفاع گروه "
                                "یا یک‌سطری برمی‌گرداند")
                        for r, i in enumerate(idx):
                            out_rows[i] = _mr._slice_column(
                                got, [r])
                    new_cols[j] = _mr._concat_columns(out_rows) \
                        if out_rows else col
            else:
                if type(col) is not np.ndarray \
                        or col.dtype == bool:
                    err("grouptransform",
                        f"روش '{method_name}' روی متغیر عددی "
                        f"است؛ {t.names[j]!r} عددی نیست")
                out = np.empty((t.height, col.shape[1]),
                               dtype=float)
                for idx in groups.values():
                    for c in range(col.shape[1]):
                        out[idx, c] = transform_values(
                            method_name,
                            np.asarray(col[idx, c], dtype=float))
                new_cols[j] = out
        # غلام (گام ۱۴۶۶، X30/X32): متغیر بازهٔ واحد وقت به
        # خروجی افزوده می‌شود و واحد/توضیح متغیرهای موجود با
        # ستون‌های افزوده هم‌طول می‌ماند، نه اینکه بیفتد
        if replace:
            names = list(t.names)
            cols = [new_cols.get(j, _mr._copy_value(t.cols[j]))
                    for j in range(t.width)]
        else:
            names = list(t.names)
            cols = [_mr._copy_value(c) for c in t.cols]
            prefix = method_name or "fun"
            for j in didx:
                cand = f"{prefix}_{t.names[j]}"
                base, k = cand, 0
                while cand in names:
                    k += 1
                    cand = f"{base}_{k}"
                names.append(cand)
                cols.append(new_cols[j])
        for bin_name, bin_col in bin_vars:
            cand, base, k = bin_name, bin_name, 0
            while cand in names:
                k += 1
                cand = f"{base}_{k}"
            names.append(cand)
            cols.append(bin_col)
        meta = meta_of(t)
        for field in ("var_units", "var_descriptions"):
            if meta[field] is not None:
                vals = list(meta[field])
                vals += [""] * max(0, t.width - len(vals))
                vals += [""] * (len(names) - t.width)
                meta[field] = vals
        return as_meta(TableArray(
            names, cols, t.rownames, t.rowtimes, t.time_name),
            **meta)

    def grouptransform(it, a):
        if a and isinstance(a[0], TableArray):
            return grouptransform_table(it, a)
        return ORIG["grouptransform"](it, a)

    def grouping_column(v):
        """One findgroups grouping variable as (shape, keys,
        sortkeys, rebuild) where rebuild(values) makes the ID
        column of the same type."""
        if isinstance(v, CategoricalArray):
            keys = [None if x is None else ("cat", x)
                    for x in v.flat_column_major()]
            sorts = [(1, 0) if x is None
                     else (0, v.cats.index(x))
                     for x in v.flat_column_major()]

            def rebuild(vals, v=v):
                return as_protected(CategoricalArray(
                    [[x[1]] for x in vals], v.cats, v.ordinal),
                    getattr(v, "protected", None))
            return v.shape, keys, sorts, rebuild
        if isinstance(v, StringArray):
            keys = [None if x is None else ("txt", x)
                    for x in v.flat_column_major()]
            sorts = [(1, "") if x is None else (0, x)
                     for x in v.flat_column_major()]

            def rebuild(vals):
                return StringArray([[x[1]] for x in vals])
            return v.shape, keys, sorts, rebuild
        if isinstance(v, CellArray) and text_items(v) is not None:
            _shape, texts = text_items(v)
            keys = [None if x in (None, "") else ("txt", x)
                    for x in texts]
            sorts = [(1, "") if x in (None, "") else (0, x)
                     for x in texts]

            def rebuild(vals):
                return CellArray([[x[1]] for x in vals])
            return v.shape, keys, sorts, rebuild
        if isinstance(v, (DateTimeArray, DurationArray)):
            flat = v.flat_column_major()
            keys = [None if math.isnan(x) else ("num", float(x))
                    for x in flat]
            sorts = [(1, 0.0) if math.isnan(x) else (0, float(x))
                     for x in flat]

            def rebuild(vals, v=v):
                return v._spawn([[x[1]] for x in vals])
            return v.shape, keys, sorts, rebuild
        if isinstance(v, str):
            return (1, 1), [("txt", v)], [(0, v)], \
                lambda vals: CellArray([[x[1]] for x in vals])
        if type(v) is np.ndarray:
            arr = v.reshape(_mr._matlab_shape(v.shape))
            if arr.dtype == bool:
                flat = [bool(x) for x in arr.ravel(order="F")]
                keys = [("log", x) for x in flat]
                sorts = [(0, float(x)) for x in flat]

                def rebuild(vals):
                    return np.array([[x[1]] for x in vals],
                                    dtype=bool).reshape(-1, 1)
                return arr.shape, keys, sorts, rebuild
            flat = [float(x) for x in arr.ravel(order="F")]
            keys = [None if math.isnan(x) else ("num", x)
                    for x in flat]
            sorts = [(1, 0.0) if math.isnan(x) else (0, x)
                     for x in flat]

            def rebuild(vals):
                return np.array([[x[1]] for x in vals],
                                dtype=float).reshape(-1, 1)
            return arr.shape, keys, sorts, rebuild
        err("findgroups",
            "متغیر گروه‌بندی عددی/منطقی/متنی/categorical/"
            "datetime باشد")

    def findgroups(it, a):
        if not a:
            err("findgroups", "[G,ID] = findgroups(A)")
        if isinstance(a[0], TableArray):
            if len(a) != 1:
                err("findgroups",
                    "[G,TID] = findgroups(T) یک جدول می‌گیرد")
            t = a[0]
            cols = [grouping_column(c) for c in t.cols]
            shape = (t.height, 1)
            per_col = []
            for _s, keys, sorts, _r in cols:
                per_col.append((keys, sorts))
            rows = []
            for i in range(t.height):
                if any(keys[i] is None for keys, _s in per_col):
                    rows.append(None)
                else:
                    rows.append(tuple(keys[i]
                                      for keys, _s in per_col))
            uniq = sorted({r for r in rows if r is not None},
                          key=lambda r: tuple(
                              per_col[k][1][
                                  next(i for i in range(t.height)
                                       if rows[i] == r)]
                              for k in range(len(per_col))))
            index = {r: k + 1 for k, r in enumerate(uniq)}
            g = np.array([[float(index[r]) if r is not None
                           else float("nan")] for r in rows])
            tid_cols = []
            for k, (_s, _keys, _sorts, rebuild) in \
                    enumerate(cols):
                tid_cols.append(rebuild([r[k] for r in uniq]))
            tid = MetaTable(list(t.names), tid_cols)
            return multi_out(it, [g, tid])
        cols = [grouping_column(v) for v in a]
        shape = cols[0][0]
        for s, _k, _so, _r in cols:
            if s != shape:
                err("findgroups",
                    "همهٔ متغیرهای گروه‌بندی هم‌اندازه‌اند")
        rows, row_sorts = [], []
        for i in range(cols[0][1].__len__()):
            if any(keys[i] is None for _s, keys, _so, _r in cols):
                rows.append(None)
            else:
                rows.append(tuple(keys[i]
                                  for _s, keys, _so, _r in cols))
            row_sorts.append(tuple(sorts[i]
                                   for _s, _k, sorts, _r in cols))
        sort_of = {}
        for r, s in zip(rows, row_sorts):
            if r is not None:
                sort_of[r] = s
        uniq = sorted(sort_of, key=lambda r: sort_of[r])
        index = {r: k + 1 for k, r in enumerate(uniq)}
        flat_g = [float(index[r]) if r is not None
                  else float("nan") for r in rows]
        g = np.empty(shape, dtype=float)
        for i, val in enumerate(flat_g):
            g[np.unravel_index(i, shape, order="F")] = val
        outs = [g]
        for k, (_s, _keys, _sorts, rebuild) in enumerate(cols):
            outs.append(rebuild([r[k] for r in uniq]))
        return multi_out(it, outs)

    # ------------------------------------------------------ D6/D7 cats
    def cat_arg(name, a):
        if not a or not isinstance(a[0], CategoricalArray):
            err(name, f"{name} یک categorical می‌خواهد")
        return a[0]

    def cat_names_arg(name, v, what="نام رده‌ها"):
        items = text_items(v)
        if items is None:
            err(name, f"{what} سلول رشته‌ها یا آرایهٔ رشته باشد")
        names = items[1]
        if any(n is None for n in names):
            err(name, f"{what} نام گمشده نمی‌گیرد")
        return list(names)

    def format_number(x):
        return _mr._format_number(x)

    def datetime_name(x):
        if math.isnan(x):
            return None
        text = _mr._datetime_text(x)
        return text

    def duration_name(x):
        if math.isnan(x):
            return None
        return _mr._duration_text(x, "d")

    def categorical(it, a):
        if not a:
            return ProtectedCat([[]], (), False)
        values = a[0]
        rest = list(a[1:])
        ordinal = None
        protected = None
        while len(rest) >= 2 and text_of(rest[-2]) is not None \
                and text_of(rest[-2]).strip().lower() in (
                    "ordinal", "protected"):
            key = text_of(rest[-2]).strip().lower()
            flag = rest[-1]
            if type(flag) is not np.ndarray or flag.size != 1:
                err("categorical",
                    f"'{key}' true/false می‌خواهد")
            if key == "ordinal":
                ordinal = bool(flag.item())
            else:
                protected = bool(flag.item())
            rest = rest[:-2]
        if len(rest) > 2:
            err("categorical",
                "categorical(values[,valueset[,catnames]]"
                "[,'Ordinal',tf][,'Protected',tf]) است")
        ordinal = bool(ordinal)
        if ordinal and protected is False:
            err("categorical",
                "categorical ترتیبی همیشه محافظت‌شده است؛ "
                "'Protected',false با 'Ordinal',true نمی‌آید")
        if protected is None:
            protected = ordinal
        # element grid of raw values, shape preserved; raw entries
        # are (kind, value) with value None for missing
        if isinstance(values, CategoricalArray):
            shape = values.shape
            raw = [None if x is None else ("txt", x)
                   for x in values.flat_column_major()]
            kind = "txt"
            if not rest and ordinal is False \
                    and protected == getattr(values, "protected",
                                             values.ordinal):
                return as_protected(values.copy(), protected) \
                    if isinstance(values, ProtectedCat) \
                    else as_protected(values, protected)
        elif isinstance(values, (DateTimeArray, DurationArray)):
            shape = values.shape
            kind = "dt" if isinstance(values, DateTimeArray) \
                else "du"
            raw = [None if math.isnan(x) else (kind, float(x))
                   for x in values.flat_column_major()]
        elif text_items(values) is not None:
            shape, texts = text_items(values)
            kind = "txt"
            raw = [None if x is None else ("txt", x.strip())
                   for x in texts]
        elif type(values) is np.ndarray:
            arr = values.reshape(_mr._matlab_shape(values.shape))
            if arr.ndim > 2:
                err("categorical", "آرایهٔ چندبعدی نمی‌شود")
            shape = arr.shape
            if arr.dtype == bool:
                kind = "log"
                raw = [("log", bool(x))
                       for x in arr.ravel(order="F")]
            else:
                if np.iscomplexobj(arr):
                    err("categorical",
                        "مقدار مختلط categorical نمی‌شود")
                kind = "num"
                raw = [None if math.isnan(float(x))
                       else ("num", float(x))
                       for x in arr.ravel(order="F")]
        else:
            err("categorical",
                "categorical از رشته، سلول رشته‌ها، عدد، منطقی، "
                "datetime یا duration ساخته می‌شود")

        def valueset_of(v):
            if isinstance(v, CategoricalArray):
                return [("txt", c) for c in v.cats], "txt"
            if isinstance(v, (DateTimeArray, DurationArray)):
                k = "dt" if isinstance(v, DateTimeArray) else "du"
                return [None if math.isnan(x) else (k, float(x))
                        for x in v.flat_column_major()], k
            if text_items(v) is not None:
                _s, texts = text_items(v)
                return [None if x is None else ("txt", x.strip())
                        for x in texts], "txt"
            if type(v) is np.ndarray:
                arr = v.reshape(_mr._matlab_shape(v.shape))
                if arr.dtype == bool:
                    return [("log", bool(x))
                            for x in arr.ravel(order="F")], "log"
                return [None if math.isnan(float(x))
                        else ("num", float(x))
                        for x in arr.ravel(order="F")], "num"
            err("categorical", "valueset نامعتبر است")

        def default_name(entry):
            k, x = entry
            if k == "txt":
                return x
            if k == "num":
                return format_number(x)
            if k == "log":
                return "true" if x else "false"
            if k == "dt":
                return datetime_name(x)
            return duration_name(x)

        if rest:
            vset, vkind = valueset_of(rest[0])
            if vkind != kind and not (kind == "txt"
                                      and vkind == "txt"):
                err("categorical",
                    "valueset هم‌نوع مقادیر باشد")
            seen = [e for e in vset if e is not None]
            if len(set(seen)) != len(seen):
                err("categorical",
                    "valueset مقدارهای یکتا می‌خواهد")
            if len(rest) == 2:
                catnames = cat_names_arg("categorical", rest[1],
                                         "catnames")
                if len(catnames) != len(vset):
                    err("categorical",
                        f"{len(vset)} مقدار در valueset و "
                        f"{len(catnames)} نام رده؛ شمارشان "
                        "یکی باشد")
            else:
                catnames = []
                for e in vset:
                    if e is None:
                        err("categorical",
                            "valueset گمشده نام رده می‌خواهد: "
                            "categorical(x,valueset,catnames)")
                    catnames.append(default_name(e))
            # duplicate catnames merge values into one category,
            # in first-appearance order
            cats = []
            for n in catnames:
                if n not in cats:
                    cats.append(n)
            lookup = {}
            missing_name = None
            for e, n in zip(vset, catnames):
                if e is None:
                    missing_name = n
                else:
                    lookup[e] = n
            elems = [missing_name if e is None
                     else lookup.get(e) for e in raw]
        else:
            if kind == "log":
                cats = ["false", "true"]
                elems = ["true" if e[1] else "false" for e in raw]
            else:
                present = sorted(
                    {e for e in raw if e is not None},
                    key=lambda e: e[1])
                cats = [default_name(e) for e in present]
                if len(set(cats)) != len(cats):
                    err("categorical",
                        "نام رده‌های عددی نزدیک به هم یکی شد؛ "
                        "catnames صریح بده")
                lookup = dict(zip(present, cats))
                elems = [None if e is None else lookup[e]
                         for e in raw]
        rows = [[elems[j * shape[0] + i] for j in range(shape[1])]
                for i in range(shape[0])] if shape[0] else []
        return ProtectedCat(rows, cats, ordinal,
                            ncols=shape[1], protected=protected)

    def rebuild_cat(c, rows=None, cats=None, ordinal=None):
        return ProtectedCat(
            [list(r) for r in (c.data if rows is None else rows)],
            c.cats if cats is None else cats,
            c.ordinal if ordinal is None else ordinal,
            ncols=c.shape[1],
            protected=getattr(c, "protected", c.ordinal))

    def countcats(it, a):
        c = cat_arg("countcats", a)
        if len(a) > 2:
            err("countcats", "countcats(C) یا countcats(C,dim) است")
        dim = None
        if len(a) == 2:
            if type(a[1]) is not np.ndarray or a[1].size != 1:
                err("countcats", "dim عدد باشد")
            d = float(a[1].item())
            if d not in (1.0, 2.0):
                err("countcats", "dim یک یا دو باشد")
            dim = int(d)
        if dim is None:
            # a vector counts as a column; a matrix counts down
            # each column (first dimension)
            dim = 2 if c.shape[0] == 1 and c.shape[1] > 1 \
                and False else 1
            if min(c.shape) == 1:
                flat = c.flat_column_major()
                return np.array(
                    [[float(flat.count(n))] for n in c.cats]
                ).reshape(-1, 1) if c.cats \
                    else np.empty((0, 1))
        if dim == 1:
            return np.array(
                [[float([c.data[i][j]
                          for i in range(c.shape[0])]
                         .count(n))
                  for j in range(c.shape[1])]
                 for n in c.cats], dtype=float).reshape(
                     len(c.cats), c.shape[1])
        return np.array(
            [[float(row.count(n)) for n in c.cats]
             for row in c.data], dtype=float).reshape(
                 c.shape[0], len(c.cats))

    def natural_key(s):
        return tuple(int(p) if p.isdigit() else p
                     for p in re.split(r"(\d+)", s))

    def reordercats(it, a):
        c = cat_arg("reordercats", a)
        if len(a) == 1:
            order = sorted(c.cats, key=natural_key)
            return rebuild_cat(c, cats=order)
        if len(a) != 2:
            err("reordercats",
                "reordercats(C) یا reordercats(C,neworder) است")
        if type(a[1]) is np.ndarray:
            idx = [float(x) for x in a[1].ravel(order="F")]
            if sorted(idx) != [float(k + 1)
                               for k in range(len(c.cats))]:
                err("reordercats",
                    "neworder عددی جایگشت 1 تا شمار رده‌ها باشد")
            order = [c.cats[int(k) - 1] for k in idx]
        else:
            order = cat_names_arg("reordercats", a[1], "neworder")
            if set(order) != set(c.cats) \
                    or len(order) != len(c.cats):
                err("reordercats",
                    "neworder باید همهٔ رده‌ها را دقیقاً یک بار "
                    "داشته باشد")
        return rebuild_cat(c, cats=order)

    def cat_selector(name, c, v, what):
        """Category names or indices -> list of category names."""
        if type(v) is np.ndarray:
            out = []
            for x in v.ravel(order="F"):
                k = float(x)
                if k != int(k) or not 1 <= k <= len(c.cats):
                    err(name, f"{what} اندیس رده بیرون از "
                              f"1..{len(c.cats)} است")
                out.append(c.cats[int(k) - 1])
            return out
        return cat_names_arg(name, v, what)

    def renamecats(it, a):
        c = cat_arg("renamecats", a)
        if len(a) == 2:
            new = cat_names_arg("renamecats", a[1], "newnames")
            if len(new) != len(c.cats):
                err("renamecats",
                    "newnames به شمار رده‌ها نام می‌خواهد")
            old = list(c.cats)
        elif len(a) == 3:
            old = cat_selector("renamecats", c, a[1], "old")
            new = cat_names_arg("renamecats", a[2], "new")
            if len(old) != len(new):
                err("renamecats", "شمار old و new یکی باشد")
        else:
            err("renamecats",
                "renamecats(C,newnames) یا "
                "renamecats(C,old,new) است")
        unknown = [n for n in old if n not in c.cats]
        if unknown:
            err("renamecats", f"ردهٔ {unknown[0]!r} در C نیست")
        if len(set(old)) != len(old):
            err("renamecats", "old نام تکراری دارد")
        if any(n == "" for n in new):
            err("renamecats", "نام تازهٔ رده تهی نمی‌شود")
        mapping = dict(zip(old, new))
        cats = [mapping.get(n, n) for n in c.cats]
        if len(set(cats)) != len(cats):
            err("renamecats",
                "نام تازه با ردهٔ موجود یکی شد")
        rows = [[mapping.get(x, x) if x is not None else None
                 for x in row] for row in c.data]
        return rebuild_cat(c, rows=rows, cats=cats)

    def addcats(it, a):
        c = cat_arg("addcats", a)
        if len(a) not in (2, 4):
            err("addcats",
                "addcats(C,newcats[,'Before',cat|'After',cat])")
        new = cat_names_arg("addcats", a[1], "newcats")
        if any(n == "" for n in new):
            err("addcats", "نام ردهٔ تازه تهی نمی‌شود")
        if len(set(new)) != len(new):
            err("addcats", "newcats نام تکراری دارد")
        fresh = [n for n in new if n not in c.cats]
        cats = list(c.cats)
        if len(a) == 4:
            where = (text_of(a[2]) or "").strip().lower()
            if where not in ("before", "after"):
                err("addcats",
                    "گزینه 'Before' یا 'After' است")
            target = text_of(a[3])
            if target is None or target not in cats:
                err("addcats",
                    f"ردهٔ {target!r} در C نیست تا "
                    f"{where} آن افزوده شود")
            pos = cats.index(target) + (1 if where == "after"
                                        else 0)
            cats[pos:pos] = fresh
        else:
            if c.ordinal and fresh:
                err("addcats",
                    "categorical ترتیبی جایگاه می‌خواهد: "
                    "addcats(C,newcats,'Before',cat) یا "
                    "'After',cat")
            cats.extend(fresh)
        return rebuild_cat(c, cats=cats)

    def removecats(it, a):
        c = cat_arg("removecats", a)
        if len(a) == 1:
            used = {x for x in c.flat_column_major()
                    if x is not None}
            cats = [n for n in c.cats if n in used]
        elif len(a) == 2:
            drop = cat_selector("removecats", c, a[1], "oldcats")
            unknown = [n for n in drop if n not in c.cats]
            if unknown:
                err("removecats",
                    f"ردهٔ {unknown[0]!r} در C نیست")
            cats = [n for n in c.cats if n not in set(drop)]
        else:
            err("removecats",
                "removecats(C) یا removecats(C,oldcats) است")
        keep = set(cats)
        rows = [[x if x in keep else None for x in row]
                for row in c.data]
        return rebuild_cat(c, rows=rows, cats=cats)

    def mergecats(it, a):
        c = cat_arg("mergecats", a)
        if len(a) not in (2, 3):
            err("mergecats",
                "mergecats(C,oldcats[,newcat]) است")
        group = cat_names_arg("mergecats", a[1], "oldcats")
        unknown = [n for n in group if n not in c.cats]
        if unknown:
            err("mergecats", f"ردهٔ {unknown[0]!r} در C نیست")
        if c.ordinal and group:
            pos = sorted(c.cats.index(n) for n in set(group))
            if pos != list(range(pos[0], pos[0] + len(pos))):
                err("mergecats",
                    "در categorical ترتیبی رده‌های ادغام باید "
                    "پیوسته باشند")
        target = text_of(a[2]) if len(a) == 3 else \
            (group[0] if group else None)
        if target is None or target == "":
            err("mergecats", "نام ردهٔ ادغام‌شده رشته باشد")
        cats = []
        for n in c.cats:
            merged = target if n in group else n
            if merged not in cats:
                cats.append(merged)
        rows = [[target if x in group else x for x in row]
                for row in c.data]
        return rebuild_cat(c, rows=rows, cats=cats)

    def setcats(it, a):
        c = cat_arg("setcats", a)
        if len(a) != 2:
            err("setcats", "setcats(C,newcats) است")
        cats = cat_names_arg("setcats", a[1], "newcats")
        if len(set(cats)) != len(cats):
            err("setcats", "newcats نام تکراری دارد")
        keep = set(cats)
        rows = [[x if x in keep else None for x in row]
                for row in c.data]
        return rebuild_cat(c, rows=rows, cats=cats)

    def isprotected(it, a):
        if len(a) != 1 or not isinstance(a[0], CategoricalArray):
            err("isprotected", "tf = isprotected(C)")
        c = a[0]
        return np.array([[bool(c.ordinal or getattr(
            c, "protected", False))]], dtype=bool)

    # ------------------------------------------------------ D8 convert
    def table2array(it, a):
        if len(a) != 1 or not isinstance(a[0], TableArray):
            err("table2array", "A = table2array(T) جدول می‌خواهد")
        t = a[0]
        if not t.cols:
            return np.empty((t.height, 0))
        if all(type(c) is np.ndarray for c in t.cols):
            if all(c.dtype == bool for c in t.cols):
                return np.hstack(t.cols)
            if len({c.dtype for c in t.cols}) == 1:
                return np.hstack(t.cols)
            return np.hstack([c.astype(float) for c in t.cols])
        for kind in (StringArray, DateTimeArray, DurationArray):
            if all(isinstance(c, kind) for c in t.cols):
                rows = []
                for i in range(t.height):
                    row = []
                    for c in t.cols:
                        row.extend(c.data[i])
                    rows.append(row)
                return t.cols[0]._spawn(rows)
        if all(isinstance(c, CategoricalArray) for c in t.cols):
            first = t.cols[0]
            cats = list(first.cats)
            for c in t.cols[1:]:
                if c.ordinal or first.ordinal:
                    if c.cats != first.cats \
                            or c.ordinal != first.ordinal:
                        err("table2array",
                            "متغیرهای categorical ترتیبی باید "
                            "رده‌های یکسان داشته باشند")
                elif getattr(c, "protected", False) \
                        or getattr(first, "protected", False):
                    if c.cats != first.cats:
                        err("table2array",
                            "متغیرهای categorical محافظت‌شده "
                            "باید رده‌های یکسان داشته باشند")
                for n in c.cats:
                    if n not in cats:
                        cats.append(n)
            rows = []
            for i in range(t.height):
                row = []
                for c in t.cols:
                    row.extend(c.data[i])
                rows.append(row)
            return ProtectedCat(
                rows, cats, first.ordinal,
                protected=getattr(first, "protected", None))
        err("table2array",
            "همهٔ متغیرها هم‌نوع باشند (عدد، منطقی، رشته، "
            "categorical، datetime یا duration)")

    def table2struct(it, a):
        if not a or not isinstance(a[0], TableArray):
            err("table2struct", "S = table2struct(T) جدول می‌خواهد")
        t = a[0]
        to_scalar = False
        rest = list(a[1:])
        while rest:
            key = text_of(rest.pop(0))
            if key is None or key.strip().lower() != "toscalar" \
                    or not rest:
                err("table2struct",
                    "گزینه فقط 'ToScalar',true/false است")
            flag = rest.pop(0)
            if type(flag) is not np.ndarray or flag.size != 1:
                err("table2struct",
                    "'ToScalar' true/false می‌خواهد")
            to_scalar = bool(flag.item())
        if to_scalar:
            return StructArray(t.names, [[{
                name: _mr._copy_value(col)
                for name, col in zip(t.names, t.cols)}]])
        rows = []
        for i in range(t.height):
            element = {}
            for name, col in zip(t.names, t.cols):
                if isinstance(col, CellArray) \
                        and col.shape[1] == 1:
                    element[name] = _mr._copy_value(
                        col.data[i][0])
                elif isinstance(col, StringArray) \
                        and col.shape[1] == 1:
                    x = col.data[i][0]
                    element[name] = x if x is not None \
                        else StringArray([[None]])
                else:
                    element[name] = _mr._slice_column(col, [i])
            rows.append([element])
        return StructArray(t.names, rows)

    # ------------------------------------------- addvars / renamevars
    def addvars(it, a):
        if len(a) >= 2 and isinstance(a[0], TableArray):
            t = a[0]
            for i in range(1, len(a) - 1):
                key = text_of(a[i])
                if key is not None and key.strip().lower() \
                        == "newvariablenames":
                    names = name_list(
                        "addvars", a[i + 1], "NewVariableNames",
                        unique=False)
                    check_var_names("addvars",
                                    list(t.names) + names)
        out = ORIG["addvars"](it, a)
        return as_meta(out, **meta_of(a[0])) \
            if isinstance(out, TableArray) else out

    def renamevars(it, a):
        if len(a) == 3 and isinstance(a[0], TableArray):
            t = a[0]
            idx = _mr._var_indices(t, a[1], "renamevars")
            new = name_list("renamevars", a[2], "newnames",
                            count=len(idx), unique=False)
            names = list(t.names)
            for j, n in zip(idx, new):
                names[j] = n
            check_var_names("renamevars", names)
            cols = [_mr._copy_value(c) for c in t.cols]
            return as_meta(TableArray(
                names, cols, t.rownames, t.rowtimes,
                t.time_name), **meta_of(t))
        return ORIG["renamevars"](it, a)


    # ---------------- downcast wrappers (exact-type dispatchers)
    def plain_cat(c):
        return CategoricalArray([list(r) for r in c.data], c.cats,
                                c.ordinal, ncols=c.shape[1])

    def downcast(v):
        if type(v) is ProtectedCat:
            return plain_cat(v)
        if isinstance(v, TableArray) and (
                type(v) is MetaTable or any(
                    type(c) is ProtectedCat for c in v.cols)):
            return TableArray(
                list(v.names),
                [plain_cat(c) if type(c) is ProtectedCat else c
                 for c in v.cols],
                v.rownames, v.rowtimes, v.time_name)
        return v

    def downcast_wrap(name):
        def wrapped(it, a):
            return ORIG[name](it, [downcast(v) for v in a])
        return wrapped

    # ------------------------------------------------------ patches
    _Interpreter = _mr.Interpreter
    _orig_make_table = _mr._make_table
    _orig_make_timetable = _mr._make_timetable
    _orig_field_value = _Interpreter._field_value
    _orig_eval_child = _Interpreter.eval_child
    _orig_assign_path = _Interpreter._assign_path
    _orig_typed_concat = _mr._typed_concat
    _orig_grid_iassign = _Interpreter._exec_grid_iassign
    _orig_set_table_element = _Interpreter._set_table_element
    _orig_set_operand = _mr._set_operand

    def set_operand(name, v, rows, missing_equal=False):
        # core dispatches on exact type; hand it the base class
        if type(v) is ProtectedCat:
            v = CategoricalArray([list(r) for r in v.data],
                                 v.cats, v.ordinal,
                                 ncols=v.shape[1])
        return _orig_set_operand(name, v, rows, missing_equal)

    def field_value(self, base, field):
        if isinstance(base, TableArray) \
                and field == "Properties":
            return properties_struct(base)
        if isinstance(base, StructArray) \
                and field in base.fields:
            return _orig_field_value(self, base, field)
        return _orig_field_value(self, base, field)

    def eval_child(self, node):
        # T.('A B') / s.('A B'): core validates the dynamic name
        # as a struct field before dispatch; intercept only when
        # the base is a plain variable holding a table or struct
        if node[0] == "field" and len(node) == 4 and node[3] \
                and node[1][0] == "var":
            base = self.env.get(node[1][1])
            if isinstance(base, (TableArray, StructArray)):
                name_node = node[2]
                if name_node[0] != "str":
                    name = text_of(self.eval(name_node))
                else:
                    name = name_node[1]
                if name is None:
                    err("field", "نام پویا رشته باشد")
                if isinstance(base, TableArray):
                    if name == "Properties":
                        return properties_struct(base)
                    if name not in base.names:
                        err("table",
                            f"متغیر {name!r} در جدول نیست")
                    return base.cols[base.names.index(name)]
                if name not in base.fields:
                    err("struct", f"فیلد {name!r} در ساختار نیست")
                return _orig_field_value(self, base, name)
        return _orig_eval_child(self, node)

    def set_variable(t, name, value):
        if value is None:  # T.Var = [] deletes the variable
            if name not in t.names:
                err("table", f"متغیر {name!r} در جدول نیست")
            idx = [j for j, n in enumerate(t.names) if n != name]
            return as_meta(TableArray(
                [t.names[j] for j in idx],
                [t.cols[j] for j in idx],
                t.rownames, t.rowtimes, t.time_name),
                **meta_of(t))
        col, rows = normalize_column("table", value, name)
        if rows != t.height:
            # scalar assignment fills the column (documented)
            col, rows = _mr._normalize_table_column(
                value, t.height, name)
        if name in t.names:
            cols = list(t.cols)
            cols[t.names.index(name)] = col
            names = list(t.names)
        else:
            cols = list(t.cols) + [col]
            names = list(t.names) + [name]
        return as_meta(TableArray(
            names, cols, t.rownames, t.rowtimes, t.time_name),
            **meta_of(t))

    def set_property(t, field, value):
        meta = meta_of(t)
        names, cols, rownames = list(t.names), list(t.cols), \
            t.rownames
        if field == "VariableNames":
            new = name_list("table", value, "VariableNames",
                            count=t.width, unique=False)
            check_var_names("table", new)
            names = new
        elif field == "RowNames":
            if type(value) is np.ndarray and value.size == 0:
                rownames = None
            else:
                rownames = check_row_names(
                    "table", name_list("table", value, "RowNames",
                                       unique=False), t.height)
        elif field == "DimensionNames":
            dn = name_list("table", value, "DimensionNames",
                           count=2, unique=False)
            check_var_names("table", dn)
            meta["dim_names"] = dn
        elif field == "Description":
            text = text_of(value)
            if text is None:
                err("table", "Description رشته باشد")
            meta["description"] = text
        elif field in ("VariableDescriptions", "VariableUnits"):
            items = name_list("table", value, field,
                              unique=False, allow_empty=True)
            if len(items) != t.width:
                err("table",
                    f"{field} به شمار متغیرها ({t.width}) "
                    "مقدار می‌خواهد")
            meta["var_descriptions" if field
                 == "VariableDescriptions" else "var_units"] = \
                list(items)
        elif field == "UserData":
            meta["user_data"] = value
        elif field == "RowTimes":
            err("timetable",
                "RowTimes فقط خواندنی است؛ timetable تازه بساز")
        else:
            err("table",
                f"Properties فیلد {field!r} ندارد")
        return as_meta(TableArray(
            names, cols, rownames, t.rowtimes, t.time_name),
            **meta)

    def assign_path(self, value, steps, val):
        if steps and steps[0][0] in ("field", "fielddyn") \
                and isinstance(value, TableArray):
            step = steps[0]
            if step[0] == "field":
                field = step[1]
            else:
                node = step[1]
                field = node[1] if node[0] == "str" else \
                    text_of(self.eval(node))
                if field is None:
                    err("table", "نام پویا رشته باشد")
            if field == "Properties":
                if len(steps) == 1:
                    err("table",
                        "Properties یکجا نوشته نمی‌شود؛ "
                        "T.Properties.<فیلد> بنویس")
                sub = steps[1]
                if sub[0] == "field":
                    subfield = sub[1]
                elif sub[0] == "fielddyn":
                    node = sub[1]
                    subfield = node[1] if node[0] == "str" \
                        else text_of(self.eval(node))
                else:
                    err("table", "مسیر Properties نامعتبر است")
                if len(steps) > 2:
                    # T.Properties.VariableNames{1} = 'x' style:
                    # read struct, assign into it, write back
                    props = properties_struct(value)
                    updated = _orig_assign_path(
                        self, props, steps[1:], val)
                    return set_property(
                        value, subfield,
                        updated.data[0][0][subfield])
                return set_property(value, subfield, val)
            if len(steps) == 1:
                delete = type(val) is np.ndarray and val.size == 0
                return set_variable(
                    value, field, None if delete else val)
        return _orig_assign_path(self, value, steps, val)

    def typed_concat(raw):
        flat = [v for row in raw for v in row]
        tables = [v for v in flat if isinstance(v, TableArray)]
        if tables and len(raw) == 1 and len(flat) == len(tables) \
                and len(tables) > 1:
            names = [n for t in tables for n in t.names]
            check_var_names("table", names)
        cats = [v for v in flat
                if isinstance(v, CategoricalArray)]
        if cats and len(cats) == len(flat):
            protected = [c for c in cats
                         if c.ordinal or getattr(c, "protected",
                                                 False)]
            if protected and any(
                    c.cats != protected[0].cats
                    or c.ordinal != protected[0].ordinal
                    for c in cats):
                err("categorical",
                    "categorical محافظت‌شده با رده‌های متفاوت "
                    "به هم نمی‌چسبد")
            out = _orig_typed_concat(raw)
            if isinstance(out, CategoricalArray) and protected:
                return as_protected(out, True)
            return out
        return _orig_typed_concat(raw)

    def exec_grid_iassign(self, name, existing, argnodes,
                          raw_val):
        if isinstance(existing, CategoricalArray) and (
                existing.ordinal
                or getattr(existing, "protected", False)):
            new = []
            if isinstance(raw_val, CategoricalArray):
                new = [x for x in raw_val.flat_column_major()
                       if x is not None]
            elif text_items(raw_val) is not None:
                new = [x for x in text_items(raw_val)[1]
                       if x is not None]
            unknown = [x for x in new if x not in existing.cats]
            if unknown:
                err("categorical",
                    f"ردهٔ {unknown[0]!r} در categorical "
                    "محافظت‌شده نیست و افزوده نمی‌شود")
        if isinstance(existing, CategoricalArray) \
                and text_items(raw_val) is not None:
            # c(i) = 'z' / c(i) = "z": text assignment adds the
            # category to an unprotected categorical (documented)
            _s, texts = text_items(raw_val)
            cats = list(existing.cats)
            for x in texts:
                if x is not None and x not in cats:
                    cats.append(x)
            shape = _s
            rows = [[texts[j * shape[0] + i]
                     for j in range(shape[1])]
                    for i in range(shape[0])]
            raw_val = ProtectedCat(rows, cats, existing.ordinal)
            if cats != list(existing.cats):
                existing = rebuild_cat(existing, cats=cats)
                self.env[name] = existing
        _orig_grid_iassign(self, name, existing, argnodes,
                           raw_val)
        got = self.env.get(name)
        if isinstance(existing, CategoricalArray) \
                and isinstance(got, CategoricalArray) \
                and not isinstance(got, ProtectedCat):
            self.env[name] = as_protected(
                got, getattr(existing, "protected", None))

    def set_table_element(self, col, i, value):
        if isinstance(col, CategoricalArray) and (
                col.ordinal or getattr(col, "protected", False)):
            text = text_of(value)
            if text is not None and text not in col.cats:
                err("categorical",
                    f"ردهٔ {text!r} در categorical محافظت‌شده "
                    "نیست و افزوده نمی‌شود")
        return _orig_set_table_element(self, col, i, value)

    if not getattr(_mr, "_compat361_installed", False):
        _mr._compat361_installed = True
        _mr._make_table = make_table
        _mr._make_timetable = make_timetable
        _mr._typed_concat = typed_concat
        _Interpreter._field_value = field_value
        _Interpreter.eval_child = eval_child
        _Interpreter._assign_path = assign_path
        _Interpreter._exec_grid_iassign = exec_grid_iassign
        _Interpreter._set_table_element = set_table_element
        _mr._set_operand = set_operand

    def entry(name, fn, help_text, arity=None):
        # coordinator fix: keep the original runnable example
        # line so the core "every help example runs" pin holds
        if "مثال: " not in help_text:
            for line in HELP.get(name, "").splitlines():
                if line.startswith("مثال: "):
                    help_text = help_text + "\n" + line
                    break
        return (fn, help_text,
                arity or ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, CAT))

    return {
        "table": entry(
            "table", table_builtin,
            "جدول می‌سازد: table(ستون‌ها...[, 'VariableNames', "
            "نام‌ها][, 'RowNames', نام‌ها][, 'DimensionNames', "
            "{نام ردیف، نام متغیرها}]). نام متغیر عیناً می‌ماند "
            "(فاصله و آغاز با رقم مجاز است) و نام تکراری خطاست. "
            "همهٔ ستون‌ها هم‌ارتفاع‌اند؛ اسکالر کنار ستون بلند "
            "خطاست."),
        "timetable": entry(
            "timetable", timetable_builtin,
            "جدول زمانی می‌سازد: timetable(زمان‌ها، ستون‌ها..."
            "[, 'VariableNames', نام‌ها][, 'DimensionNames', "
            "نام‌ها])."),
        "array2table": entry(
            "array2table", array2table,
            "آرایه را جدول می‌کند: array2table(A[, "
            "'VariableNames', نام‌ها][, 'RowNames', نام‌ها][, "
            "'DimensionNames', نام‌ها])."),
        "struct2table": entry(
            "struct2table", struct2table,
            "ساختار را جدول می‌کند: struct2table(S[, 'AsArray', "
            "true][, 'RowNames', نام‌ها][, 'DimensionNames', "
            "نام‌ها]). AsArray ساختار اسکالر را یک‌ردیفی می‌کند."),
        "cell2table": entry(
            "cell2table", cell2table,
            "سلول را جدول می‌کند: cell2table(C[, "
            "'VariableNames', نام‌ها][, 'RowNames', نام‌ها][, "
            "'DimensionNames', نام‌ها])."),
        "height": entry(
            "height", height_width("height"),
            "height(A) شمار ردیف‌های هر آرایه یا جدول است."),
        "width": entry(
            "width", height_width("width"),
            "width(A) شمار ستون‌های هر آرایه یا جدول است."),
        "head": entry(
            "head", head_tail("head"),
            "head(T[,k]) k ردیف نخست جدول است؛ k عدد صحیح "
            "نامنفی باشد."),
        "tail": entry(
            "tail", head_tail("tail"),
            "tail(T[,k]) k ردیف واپسین جدول است؛ k عدد صحیح "
            "نامنفی باشد."),
        "summary": entry(
            "summary", summary,
            "summary(T) یا summary(A[,dim]) خلاصهٔ آماری "
            "می‌دهد؛ s = summary(...) ساختار می‌دهد: برای هر "
            "متغیر Size و Type و NumMissing و Min و Median و "
            "Max و Mean و Std؛ categorical رده‌ها و شمارشان. "
            "گزینهٔ 'Statistics' فهرست آمار را برمی‌گزیند.",
            arity=(-1, 1)),
        "innerjoin": entry(
            "innerjoin", join_tables("innerjoin", False),
            "[T,ileft,iright] = innerjoin(Tleft,Tright[, "
            "'Keys', کلیدها | 'LeftKeys',..,'RightKeys',..][, "
            "'LeftVariables',..][, 'RightVariables',..]) — "
            "کلید پیش‌فرض متغیرهای هم‌نام‌اند و خروجی بر کلید "
            "مرتب است.",
            arity=(-1, 3)),
        "outerjoin": entry(
            "outerjoin", join_tables("outerjoin", True),
            "[T,ileft,iright] = outerjoin(Tleft,Tright[, "
            "'Type','full'|'left'|'right'][, 'MergeKeys',tf][, "
            "'Keys', کلیدها | 'LeftKeys',..,'RightKeys',..]) — "
            "پیش‌فرض کلیدها جدا با پسوند _Tleft و _Tright "
            "می‌مانند.",
            arity=(-1, 3)),
        "grouptransform": entry(
            "grouptransform", grouptransform,
            "grouptransform(T,groupvars,method[,datavars]) "
            "روش‌های 'zscore' و 'norm' و 'meancenter' و "
            "'rescale' و 'meanfill' و 'linearfill' یا دستگیرهٔ "
            "تابع را در هر گروه اعمال می‌کند؛ صورت آرایه‌ای "
            "نیز هست."),
        "findgroups": entry(
            "findgroups", findgroups,
            "[G,ID] = findgroups(A) یا [G,TID] = "
            "findgroups(T) — گروه‌ها مرتب‌اند و مقدار گمشده "
            "G=NaN می‌گیرد."),
        "categorical": entry(
            "categorical", categorical,
            "categorical(مقادیر[,valueset[,catnames]][, "
            "'Ordinal',tf][, 'Protected',tf]) — نام ردهٔ "
            "تکراری مقدارها را در یک رده ادغام می‌کند؛ متن "
            "پیرامونش بریده می‌شود."),
        "isprotected": entry(
            "isprotected", isprotected,
            "isprotected(C) می‌گوید categorical محافظت‌شده "
            "است یا نه.", arity=(1, 1)),
        "countcats": entry(
            "countcats", countcats,
            "countcats(C) شمار هر رده است؛ برای ماتریس در هر "
            "ستون جداگانه می‌شمارد و countcats(C,dim) جهت را "
            "برمی‌گزیند.", arity=(-2, 1)),
        "reordercats": entry(
            "reordercats", reordercats,
            "reordercats(C) رده‌ها را الفبایی می‌کند؛ "
            "reordercats(C,neworder) ترتیب نام‌ها یا جایگشت "
            "عددی است.", arity=(-2, 1)),
        "renamecats": entry(
            "renamecats", renamecats,
            "renamecats(C,newnames) همهٔ رده‌ها را بازمی‌نامد؛ "
            "renamecats(C,old,new) گزیده را.", arity=(-3, 1)),
        "addcats": entry(
            "addcats", addcats,
            "addcats(C,newcats[,'Before',cat|'After',cat]) "
            "رده می‌افزاید؛ ترتیبی جایگاه می‌خواهد.",
            arity=(-4, 1)),
        "removecats": entry(
            "removecats", removecats,
            "removecats(C) رده‌های ناکاربرده را برمی‌دارد؛ "
            "removecats(C,oldcats) نام‌برده را.", arity=(-2, 1)),
        "mergecats": entry(
            "mergecats", mergecats,
            "mergecats(C,oldcats[,newcat]) رده‌ها را ادغام "
            "می‌کند؛ ترتیبی پیوستگی می‌خواهد.", arity=(-3, 1)),
        "setcats": entry(
            "setcats", setcats,
            "setcats(C,newcats) رده‌ها را یکجا می‌نشاند."),
        "table2array": entry(
            "table2array", table2array,
            "table2array(T) متغیرهای هم‌نوع را آرایه می‌کند؛ "
            "منطقی منطقی می‌ماند."),
        "table2struct": entry(
            "table2struct", table2struct,
            "table2struct(T[,'ToScalar',true]) ساختار می‌دهد؛ "
            "محتوای متغیر سلولی عیناً می‌نشیند.",
            arity=(-3, 1)),
        "addvars": entry(
            "addvars", addvars,
            "addvars(T,متغیرها...[, 'Before'/'After', جا][, "
            "'NewVariableNames', نام‌ها]) متغیر می‌افزاید؛ نام "
            "تکراری خطاست."),
        "intersect": entry(
            "intersect", downcast_wrap("intersect"),
            HELP.get("intersect", "اشتراک مجموعه‌ای است.")),
        "union": entry(
            "union", downcast_wrap("union"),
            HELP.get("union", "اجتماع مجموعه‌ای است.")),
        "setdiff": entry(
            "setdiff", downcast_wrap("setdiff"),
            HELP.get("setdiff", "تفاضل مجموعه‌ای است.")),
        "setxor": entry(
            "setxor", downcast_wrap("setxor"),
            HELP.get("setxor", "تفاضل متقارن مجموعه‌ای است.")),
        "ismember": entry(
            "ismember", downcast_wrap("ismember"),
            HELP.get("ismember", "عضویت در مجموعه را می‌سنجد.")),
        "convertvars": entry(
            "convertvars", downcast_wrap("convertvars"),
            HELP.get("convertvars",
                     "نوع متغیرهای جدول را بدل می‌کند.")),
        **{name: entry(name, downcast_wrap(name),
                       HELP.get(name, name))
           for name in ("unique", "ismissing", "rmmissing",
                        "standardizeMissing", "rowfun", "varfun",
                        "unstack", "stack", "mustBeUnderlyingType",
                        "groupsummary", "groupcounts")},
        "renamevars": entry(
            "renamevars", renamevars,
            "renamevars(T,کهنه،تازه) متغیر را بازمی‌نامد؛ نام "
            "تازه عیناً می‌نشیند و تکراری خطاست."),
    }
