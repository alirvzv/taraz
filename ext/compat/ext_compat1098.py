# -*- coding: utf-8 -*-
"""گام ۱۰۹۸ — خانوادهٔ table/timetable: بستن رده‌های واقعی
فازینگ ۱۰۹۴ (لاین ۱ سازگاری، ۲۰۲۶-۱۲-۳۰). mr.py دست نخورد
(لاین سرعت مالک آن است)؛ اصلاح‌ها override و پچ در همین
فایل‌اند. شاهد پیش از اصلاح، همان اسکریپت fuzz/fuzz1094.py
با بذر 10941094 روی همین ماشین: ۸٬۵۷۸ مورد، ۴۲ ناهمخوانی
در ۲۰ کلاس.

داوری هر کلاس در برابر معنای مستند MATLAB (صفحات MathWorks
در همین اجرا خوانده شد؛ Octave/Julia روی این ماشین نیست و
عددی از آن‌ها ساخته نشد):

بسته‌شده (واقعی): D01 زیرنویس vartype در T(:,vartype(...)) و
T{:,vartype(...)}؛ D02 سازندهٔ 'Size'/'VariableTypes' برای
table و timetable؛ D03 زمان سطر نامرتب timetable (سند:
«row times do not have to be ordered» و sortrows(TT) آن را
مرتب می‌کند)؛ D04 sortrows(T,'RowNames') و نام بُعد سطر در
vars؛ D05 fillmissing روی table/timetable با DataVariables؛
D06 روش‌های تجمیعی retime (mean/sum/prod/min/max/count/
firstvalue/lastvalue و دستگیره) و گام‌های ازپیش‌تعریف‌شده
('hourly'/'daily'/...) برای درون‌یابی و تجمیع؛ D07
isregular(TT)؛ D08 صورت مستند کلید نام سطر در innerjoin و
outerjoin با 'Keys','Row' (و LeftKeys/RightKeys)؛ D09
T.Variables خواندن و نوشتن؛ D11 متغیر جدولی تودرتو در
سازنده و addvars؛ D12 تطبیق نام سطر در horzcat و خطای
نام‌های ناهم‌پوشان، و حفظ timetable در الحاق افقی/عمودی؛
D13 خطای نام سطر تکراری در vertcat؛ D14 زیرنویس زمان سطر
TT(seconds(10),:) و TT(datetime(...),:)؛ D15 isequal و
isequaln جدولی؛ D16 ارتفاع زیرجدول بی‌متغیر؛ D17 istabular
(تابع تازه)؛ D19 پرکردن ترکیب گمشدهٔ unstack با NaN؛ D20
کلید تهی 0x0 در joinها.

ردشده (اوراکل فازینگ نادرست بود؛ رفتار مستند نگه داشته شد
و در نگهبان با همان صورت مستند سنجاق شد):
- D01 در removevars: سند removevars نوع vars را string و
  char و cell و pattern و numeric و logical می‌داند و
  vartype در آن نیست (برخلاف movevars/convertvars که
  vartype را صریح می‌پذیرند)؛ پس removevars(T,vartype(...))
  همچنان خطاست.
- D08 صورت پیش‌فرض: کلید پیش‌فرض innerjoin/outerjoin/join
  متغیرهای هم‌نام است، نه نام سطر؛ نام سطر فقط با
  'Keys','Row' کلید می‌شود (سند innerjoin). پس
  innerjoin(T,U) با Var1 مشترک روی مقدار Var1 جفت می‌شود.
- D10 جدول ساده: سند issorted نوع ورودی را timetable
  می‌داند و table در فهرست نیست؛ برای جدول issortedrows
  هست. issorted(TT) بر زمان سطر بسته شد و issorted(T)
  همچنان خطاست.
- D11 در addvars: هر ورودی addvars یک متغیر تازه است و
  ورودی جدولی متغیر تودرتو می‌شود (نام Var3)، نه این‌که
  متغیرهایش تک‌تک بنشینند؛ پس addvars(T,table(...,'C')).C
  در MATLAB هم نیست و دسترسی درست .Var3.C است.
- D18 ترتیب آرگومان: صورت مستند synchronize(TT1,TT2,
  'regular',method,'TimeStep',dt) است و روش پس از جفت
  نام-مقدار نمی‌آید؛ افزون بر آن نام تکراری Var1 در خروجی
  Var1_1 و Var1_2 می‌شود و .Var1 نیست. صورت مستند از پیش
  کار می‌کرد و در نگهبان سنجیده شد.

محدودیت‌های صادقانه: پچ‌ها روی helperهای mr.py و متدهای
Interpreter نشسته‌اند چون مالکیت mr.py در این اجرا با لاین
دیگر است و ext_compat1098 در ترتیب بارگذاری پیش از
ext_compat181 تا 996 می‌نشیند (مرتب‌سازی الفبایی نام فایل)،
پس override بازگشتی برای نام‌های مالکِ آن ماژول‌ها
(innerjoin و outerjoin و unstack و addvars و horzcat و
vertcat و synchronize) کار نمی‌کند و رهگیری از call_named
و _typed_concat و _make_timetable انجام شد. تجمیع retime
مقدار گمشده را در mean/sum/prod/min/max پخش می‌کند و count
شمار مقدارهای نامفقود bin است؛ bin تهی برای sum
صفر و prod یک و count صفر و بقیه گمشده است. وابستگی تازه
جز numpy نیست (scipy فقط از مسیر lazy موجود برای
spline/pchip/makima در retime، مثل fillmissing).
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
    CalendarDurationArray = H["CalendarDurationArray"]

    import mr as _mr

    ORIG = {n: _mr.BUILTINS[n] for n in (
        "sortrows", "retime", "fillmissing", "isregular",
        "issorted", "isequal", "isequaln", "removevars")
        if n in _mr.BUILTINS}
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for nm in names:
            CATEGORY[nm] = title
    CAT = CATEGORY.get("table", "جدول و داده")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def logical(b):
        return _mr._logical_scalar(bool(b))

    def is_selector(v):
        return type(v).__name__ == "VarTypeSelector" \
            and hasattr(v, "type_name")

    def text_items(v):
        return _mr._text_items(v)

    def dim_names(t):
        dn = getattr(t, "dim_names", None)
        if dn:
            return list(dn)
        return [t.time_name if t.is_timetable else "Row",
                "Variables"]

    def row_label(t):
        return dim_names(t)[0]

    def set_height(t, h):
        t._height1098 = int(h)
        if hasattr(t, "height_override"):
            t.height_override = int(h)
        return t

    def fix_zero_width(t, h):
        if isinstance(t, TableArray) and t.width == 0:
            set_height(t, h)
        return t

    def like(t, names, cols, rows=None, rownames=None):
        out = t._like(names, cols, rows=rows,
                      rownames=rownames)
        if out.width == 0:
            set_height(out, len(rows) if rows is not None
                       else t.height)
        return out

    def slice_col(col, rows):
        return _mr._slice_column(col, list(rows))

    def copy_val(v):
        return _mr._copy_value(v)

    # ------------------------------------------------ vartype match
    def vartype_matches(type_name, col):
        if type(col) is np.ndarray:
            kind = col.dtype.kind
            if type_name == "logical":
                return col.dtype == bool
            if type_name == "numeric":
                return kind in "fiuc"
            if type_name == "float":
                return kind == "f"
            if type_name == "double":
                return col.dtype == np.float64
            if type_name == "single":
                return col.dtype == np.float32
            if type_name == "integer":
                return kind in "iu"
            return col.dtype.name == type_name
        if type_name == "cellstr":
            return isinstance(col, CellArray) and all(
                isinstance(v, str)
                for row in col.data for v in row)
        if type_name == "char":
            return isinstance(col, str)
        if type_name == "cell":
            return isinstance(col, CellArray)
        if type_name == "struct":
            return isinstance(col, StructArray)
        if type_name == "table":
            return isinstance(col, TableArray) \
                and not col.is_timetable
        if type_name == "timetable":
            return isinstance(col, TableArray) \
                and col.is_timetable
        if type_name == "string":
            return isinstance(col, StringArray) \
                and not is_selector(col)
        if type_name == "categorical":
            return isinstance(col, CategoricalArray)
        if type_name == "datetime":
            return isinstance(col, DateTimeArray)
        if type_name == "duration":
            return isinstance(col, DurationArray)
        if type_name == "calendarduration":
            return isinstance(col, CalendarDurationArray)
        if type_name == "function_handle":
            return isinstance(col, CellArray) and all(
                type(v).__name__ == "FunctionHandle"
                for row in col.data for v in row)
        return False

    def selector_indices(t, spec):
        return [j for j, c in enumerate(t.cols)
                if vartype_matches(spec.type_name, c)]

    def var_spec_names(name, t, spec, what="vars"):
        """Variable names from a vars argument, or None when the
        form is not confidently parseable here."""
        if is_selector(spec):
            return [t.names[j]
                    for j in selector_indices(t, spec)]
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

    def parse_pairs(name, rest, allowed):
        """Name-value pairs -> dict; None when malformed (the
        owner implementation then raises its own error)."""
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

    # ------------------------------------------------------ patches
    _allow_unsorted = [False]

    def install_patches():
        if getattr(_mr, "_compat1098_installed", False):
            return
        _mr._compat1098_installed = True
        Interp = _mr.Interpreter

        # D16: a zero-variable table keeps its height.  The
        # height rides on _height1098 (and MetaTable's
        # height_override where present); core height derives
        # from columns/rownames/rowtimes and loses it at width 0.
        _orig_height = TableArray.height

        def height_prop(self):
            h = _orig_height.fget(self)
            if h == 0 and not self.cols \
                    and not self.rownames \
                    and self.rowtimes is None:
                return int(getattr(self, "_height1098", 0)
                           or 0)
            return h

        TableArray.height = property(height_prop)

        # D01: vartype selector in subscript variable position
        # (T(:,vartype(...)), T{:,vartype(...)} and every other
        # _var_indices caller; removevars rejects it separately).
        _orig_var_indices = _mr._var_indices

        def var_indices(t, spec, name):
            if is_selector(spec):
                return selector_indices(t, spec)
            return _orig_var_indices(t, spec, name)

        _mr._var_indices = var_indices

        # D11: nested table/timetable variable.
        _orig_normalize = _mr._normalize_table_column

        def normalize_column(v, height, name):
            if isinstance(v, TableArray):
                rows = v.height
                if height is not None and rows != height:
                    raise EvalError(
                        f"متغیر {name} {rows} سطر دارد ولی جدول "
                        f"{height} سطر است؛ همهٔ متغیرها "
                        "هم‌ارتفاع باشند")
                return copy_val(v), \
                    rows if height is None else height
            return _orig_normalize(v, height, name)

        _mr._normalize_table_column = normalize_column

        _orig_slice = _mr._slice_column

        def slice_column(col, rows_idx):
            if isinstance(col, TableArray):
                rows = list(rows_idx)
                return like(
                    col, list(col.names),
                    [_mr._slice_column(c, rows)
                     for c in col.cols], rows=rows)
            return _orig_slice(col, rows_idx)

        _mr._slice_column = slice_column

        _orig_concat_cols = _mr._concat_columns

        def concat_columns(parts):
            if parts and isinstance(parts[0], TableArray):
                first = parts[0]
                for p in parts:
                    if not isinstance(p, TableArray) \
                            or p.names != first.names \
                            or p.is_timetable \
                            != first.is_timetable:
                        raise EvalError(
                            "ستون‌های جدول هم‌نوع نیستند")
                cols = [_mr._concat_columns(
                    [p.cols[j] for p in parts])
                    for j in range(first.width)]
                rownames = None
                if all(p.rownames for p in parts):
                    rownames = [r for p in parts
                                for r in p.rownames]
                rowtimes = None
                if first.is_timetable:
                    rowtimes = first.rowtimes._spawn(
                        [list(r) for p in parts
                         for r in p.rowtimes.data])
                out = TableArray(list(first.names), cols,
                                 rownames, rowtimes,
                                 first.time_name)
                return fix_zero_width(
                    out, sum(p.height for p in parts))
            return _orig_concat_cols(parts)

        _mr._concat_columns = concat_columns

        # D15: isequal/isequaln on tables, also nested in cells.
        _orig_isequal = _mr._isequal_value

        def isequal_value(a, b, nan_equal):
            if isinstance(a, TableArray) \
                    or isinstance(b, TableArray):
                if not (isinstance(a, TableArray)
                        and isinstance(b, TableArray)):
                    return False
                if a.is_timetable != b.is_timetable \
                        or a.names != b.names \
                        or (a.rownames or None) \
                        != (b.rownames or None) \
                        or dim_names(a) != dim_names(b) \
                        or a.height != b.height:
                    return False
                if a.is_timetable and not _orig_isequal(
                        a.rowtimes, b.rowtimes, nan_equal):
                    return False
                return all(
                    _mr._isequal_value(x, y, nan_equal)
                    for x, y in zip(a.cols, b.cols))
            return _orig_isequal(a, b, nan_equal)

        _mr._isequal_value = isequal_value

        # D12/D13: horzcat row-name matching, vertcat duplicate
        # row names, timetable kind preserved in concatenation.
        _orig_typed_concat = _mr._typed_concat

        def typed_concat(raw):
            flat = [c for row in raw for c in row]
            tables = [c for c in flat
                      if isinstance(c, TableArray)]
            if tables and len(tables) == len(flat) \
                    and len(flat) > 1:
                if len(raw) == 1:
                    return horzcat_tables(raw, flat)
                if all(len(row) == 1 for row in raw):
                    return vertcat_tables(raw, flat)
            return _orig_typed_concat(raw)

        def horzcat_tables(raw, flat):
            first = flat[0]
            if all(t.is_timetable for t in flat):
                base = [r[0] for r in first.rowtimes.data]
                reordered = [first]
                for t in flat[1:]:
                    times = [r[0] for r in t.rowtimes.data]
                    if sorted(times) != sorted(base) \
                            or len(set(times)) != len(times) \
                            or len(set(base)) != len(base):
                        raise EvalError(
                            "الحاق افقی timetableها: زمان "
                            "سطرها باید یکسان باشد؛ برای "
                            "هم‌زمان‌سازی synchronize بزن")
                    order = [times.index(x) for x in base]
                    reordered.append(like(
                        t, list(t.names),
                        [slice_col(c, order) for c in t.cols],
                        rows=order))
                names = [nm for t in reordered
                         for nm in t.names]
                cols = [c for t in reordered for c in t.cols]
                out = like(first, names, cols)
                out.rowtimes = copy_val(first.rowtimes)
                out.rownames = None
                out.time_name = first.time_name
                return out
            if any(t.is_timetable for t in flat):
                raise EvalError(
                    "الحاق افقی table و timetable با هم نمی‌شود")
            if any(t.rownames for t in flat):
                if not all(t.rownames for t in flat):
                    raise EvalError(
                        "الحاق افقی جدول‌ها: یا همه نام سطر "
                        "داشته باشند یا هیچ‌کدام")
                base = list(first.rownames)
                reordered = [first]
                for t in flat[1:]:
                    if set(t.rownames) != set(base):
                        raise EvalError(
                            "الحاق افقی جدول‌ها: نام سطرها "
                            "باید یکسان باشد (ترتیب مهم نیست)")
                    order = [t.rownames.index(r) for r in base]
                    reordered.append(like(
                        t, list(t.names),
                        [slice_col(c, order) for c in t.cols],
                        rows=order))
                return _orig_typed_concat([reordered])
            return _orig_typed_concat(raw)

        def vertcat_tables(raw, flat):
            if all(t.rownames for t in flat):
                seen = set()
                for t in flat:
                    for r in t.rownames:
                        if r in seen:
                            raise EvalError(
                                "الحاق عمودی جدول‌ها: نام سطر "
                                f"تکراری {r!r}؛ نام سطرها باید "
                                "یکتا بمانند")
                        seen.add(r)
            out = _orig_typed_concat(raw)
            if all(t.is_timetable for t in flat) \
                    and isinstance(out, TableArray):
                kinds = {type(t.rowtimes) for t in flat}
                if len(kinds) != 1:
                    raise EvalError(
                        "الحاق عمودی timetableها: زمان سطرها "
                        "هم‌نوع باشد")
                out.rowtimes = flat[0].rowtimes._spawn(
                    [list(r) for t in flat
                     for r in t.rowtimes.data])
                out.rownames = None
                out.time_name = flat[0].time_name
            return out

        _mr._typed_concat = typed_concat

        # D03: timetable row times need not be sorted.  Only the
        # constructor path relaxes; retime newTimes still must
        # be sorted (core _row_times keeps that check).
        _orig_row_times = _mr._row_times

        def row_times(v, name="timetable"):
            if _allow_unsorted[0] and isinstance(
                    v, (DateTimeArray, DurationArray)):
                flat = v.flat_column_major()
                if any(x is None or np.isnan(x) for x in flat):
                    raise EvalError(
                        f"{name}: زمان سطر NaT/NaN نمی‌شود")
                return v._spawn([[x] for x in flat])
            return _orig_row_times(v, name)

        _mr._row_times = row_times

        _orig_make_timetable = _mr._make_timetable

        def make_timetable(args, var_names=None):
            _allow_unsorted[0] = True
            try:
                return _orig_make_timetable(args, var_names)
            finally:
                _allow_unsorted[0] = False

        _mr._make_timetable = make_timetable

        # D09: T.Variables contents read/write.  A variable
        # actually named 'Variables' keeps dot access, as the
        # core field lookup already does.
        _orig_field_value = Interp._field_value

        def field_value(self, base, name):
            if isinstance(base, TableArray) \
                    and name == "Variables" \
                    and name not in base.names:
                return table_contents(base)
            return _orig_field_value(self, base, name)

        Interp._field_value = field_value

        _orig_assign_path = Interp._assign_path

        def assign_path(self, value, steps, val):
            if isinstance(value, TableArray) and steps \
                    and steps[0][0] == "field" \
                    and steps[0][1] == "Variables" \
                    and "Variables" not in value.names:
                if len(steps) != 1:
                    raise EvalError(
                        "T.Variables یکجا نوشته می‌شود: "
                        "T.Variables = X")
                return set_table_contents(value, val)
            out = _orig_assign_path(self, value, steps, val)
            if isinstance(value, TableArray) \
                    and isinstance(out, TableArray) \
                    and out.width == 0 and value.width > 0 \
                    and len(steps) == 1:
                set_height(out, value.height)
            return out

        Interp._assign_path = assign_path

        # ext_compat361's final _assign_path writes a lone
        # field step as a variable without delegating, so
        # T.Variables = X is intercepted one level up, at
        # the lvalue-assignment statement.
        _orig_exec_lassign = Interp.exec_lassign

        def exec_lassign(self, name, steps, expr):
            base = self.env.get(name)
            if isinstance(base, TableArray) \
                    and steps == [("field", "Variables")] \
                    and "Variables" not in base.names:
                val = self.eval_child(expr)
                if isinstance(val, _mr.MultiOut):
                    if len(val) != 1:
                        raise EvalError(
                            "در T.Variables چند مقدار "
                            "نمی‌نشیند")
                    val = val[0]
                self.env[name] = set_table_contents(base, val)
                return
            return _orig_exec_lassign(self, name, steps, expr)

        Interp.exec_lassign = exec_lassign

        # D16: T(:,[]) keeps height.
        _orig_table_subset = Interp._table_subset

        def table_subset(self, t, argnodes):
            out = _orig_table_subset(self, t, argnodes)
            if isinstance(out, TableArray) and out.width == 0:
                rows = self._table_rows(t, argnodes[0])
                set_height(out, len(rows))
            return out

        Interp._table_subset = table_subset

        # D14: TT(rowTime, :) subscript.
        def taraz_time_rows(self, t):
            if not isinstance(t, TableArray) \
                    or not t.is_timetable:
                raise EvalError(
                    "زیرنویس زمان فقط روی timetable است: "
                    "TT(seconds(10),:)")
            if type(self) is not type(t.rowtimes):
                raise EvalError(
                    "زمان زیرنویس هم‌نوع زمان سطرها باشد "
                    f"({type(t.rowtimes).__name__})")
            times = [r[0] for r in t.rowtimes.data]
            out = []
            for x in self.flat_column_major():
                hits = [i for i, y in enumerate(times)
                        if y == x]
                if not hits:
                    raise EvalError(
                        "زمان سطر خواسته‌شده در timetable "
                        "نیست")
                out.extend(hits)
            return out

        DurationArray.taraz_time_rows = taraz_time_rows
        DateTimeArray.taraz_time_rows = taraz_time_rows

        # D02: table/timetable 'Size'/'VariableTypes' ctor.
        # eval_call routes table()/timetable() to _make_table /
        # _make_timetable (ext_compat361 replaces both after
        # this module loads), so intercept here and delegate
        # the ordinary form to those same functions with the
        # already-evaluated arguments.
        _orig_eval_call = Interp.eval_call

        def eval_call(self, name, argnodes):
            if name not in ("table", "timetable") \
                    or name in self.env \
                    or name in self.functions \
                    or name in self.classes \
                    or self._find_nested(name) is not None:
                return _orig_eval_call(self, name, argnodes)
            args = self._eval_args(argnodes)
            hints = [nd[1] if nd[0] == "var" else None
                     for nd in argnodes]
            if args and (text_of(args[0]) or "").strip() \
                    .lower() == "size":
                return size_ctor(name, args)
            if name == "table":
                return _mr._make_table(args, hints)
            return _mr._make_timetable(args, hints)

        Interp.eval_call = eval_call

        # D08/D19/D20: innerjoin/outerjoin row-label keys and
        # 0x0 key variables, unstack missing-combination fill.
        # Their owners (ext_compat361/209) load after this
        # module, so a returned override would be replaced;
        # intercept at call_named and delegate the rest.
        _orig_call_named = Interp.call_named

        def call_named(self, name, args, requested=1):
            if name in ("innerjoin", "outerjoin", "unstack") \
                    and args and isinstance(args[0], TableArray) \
                    and name not in self.functions \
                    and name not in self.classes \
                    and self._find_nested(name) is None \
                    and self._find_plain_cached(name) is None:
                if name == "unstack":
                    out = _orig_call_named(
                        self, name, args, requested)
                    unstack_fill_missing(args, out)
                    return out
                if len(args) >= 2 and isinstance(
                        args[1], TableArray):
                    return join_intercept(
                        self, name, args, requested,
                        _orig_call_named)
            if name in ("head", "tail") and args \
                    and isinstance(args[0], TableArray) \
                    and args[0].width == 0 \
                    and name not in self.functions \
                    and name not in self.classes \
                    and self._find_nested(name) is None \
                    and self._find_plain_cached(name) is None:
                out = _orig_call_named(
                    self, name, args, requested)
                if isinstance(out, TableArray):
                    k = 8
                    if len(args) > 1 \
                            and type(args[1]) is np.ndarray \
                            and args[1].size == 1:
                        k = int(args[1].ravel()[0])
                    set_height(out, max(
                        0, min(k, args[0].height)))
                return out
            return _orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    # ------------------------------------------------ D09 contents
    def table_contents(t):
        if not t.cols:
            return np.empty((t.height, 0))
        return _mr._table2array_builtin(None, [t])

    def set_table_contents(t, val):
        if isinstance(val, TableArray):
            err("Variables",
                "T.Variables آرایه می‌گیرد، نه جدول")
        widths = []
        for c in t.cols:
            if isinstance(c, TableArray):
                err("Variables",
                    "متغیر تودرتو با T.Variables نوشته "
                    "نمی‌شود")
            widths.append(c.shape[1])
        total = sum(widths)
        if type(val) is np.ndarray:
            arr = val.reshape(_mr._matlab_shape(val.shape))
            if arr.shape != (t.height, total):
                err("Variables",
                    f"X باید {t.height}x{total} باشد، "
                    f"{arr.shape[0]}x{arr.shape[1]} داده شد")
            cols, pos = [], 0
            for c, w in zip(t.cols, widths):
                piece = arr[:, pos:pos + w]
                pos += w
                if type(c) is np.ndarray:
                    cols.append(piece.astype(c.dtype)
                                if c.dtype == bool
                                else piece.astype(float)
                                if c.dtype.kind == "f"
                                else piece)
                elif isinstance(c, (DateTimeArray,
                                    DurationArray)):
                    cols.append(c._spawn(
                        [[float(x) for x in row]
                         for row in piece]))
                else:
                    err("Variables",
                        "نوشتن عددی روی متغیر غیرعددی "
                        "نمی‌نشیند؛ T.Var را بنویس")
            return like(t, list(t.names), cols)
        if isinstance(val, (StringArray, DateTimeArray,
                            DurationArray, CategoricalArray)):
            if val.shape != (t.height, total):
                err("Variables",
                    f"X باید {t.height}x{total} باشد")
            cols, pos = [], 0
            for c, w in zip(t.cols, widths):
                if type(c) is not type(val):
                    err("Variables",
                        "نوع X با همهٔ متغیرها یکی باشد")
                cols.append(c._spawn(
                    [list(val.data[i][pos:pos + w])
                     for i in range(t.height)]))
                pos += w
            return like(t, list(t.names), cols)
        err("Variables", "T.Variables = X آرایه می‌خواهد")

    # ------------------------------------------------ D02 Size ctor
    def prealloc_column(name, type_name, m):
        t = type_name.strip().lower()
        if t == "double":
            return np.full((m, 1), np.nan)
        if t == "single":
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
            return CellArray(
                [[_mr._empty_array()]] * m)
        if t == "categorical":
            return CategoricalArray([[None]] * m, ())
        if t == "datetime":
            return DateTimeArray([[np.nan]] * m)
        if t == "duration":
            return DurationArray([[np.nan]] * m)
        if t == "calendarduration":
            return CalendarDurationArray([[(0, 0, 0.0)]] * m)
        if t == "char":
            return StringArray([[""]] * m)
        if t == "struct":
            return StructArray([], [[{}]] * m)
        if t == "table":
            nested = TableArray([], [])
            return set_height(nested, m)
        err(name, f"VariableTypes نوع {type_name!r} را "
                  "پشتیبانی نمی‌کند")

    def size_ctor(name, args):
        # args[0] is 'Size'; the rest are name-value pairs.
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
        m, n = (float(x) for x in
                size_val.ravel(order="F"))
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
            rest += ["DimensionNames",
                     opts["DimensionNames"]]
        if name == "table":
            if "RowNames" in opts:
                rest += ["RowNames", opts["RowNames"]]
            out = _mr._make_table(cols + rest)
        else:
            rowtimes = None
            if "RowTimes" in opts:
                rowtimes = opts["RowTimes"]
                if not isinstance(
                        rowtimes,
                        (DateTimeArray, DurationArray)) \
                        or rowtimes.size != m:
                    err(name, f"RowTimes باید {m} زمان باشد")
            elif "StartTime" in opts and (
                    "TimeStep" in opts
                    or "SampleRate" in opts):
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
                    dt = 1.0 / (float(rate.ravel()[0])
                                * 86400.0)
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
                    out.user_data = copy_val(val)
        return fix_zero_width(out, m)

    # --------------------------------------- D08/D20 join intercept
    def spec_has_row_label(t, spec):
        label = row_label(t)
        text = text_of(spec)
        if text is not None:
            return text == label
        items = text_items(spec)
        if items is not None:
            return label in items[1]
        return False

    def join_intercept(it, name, args, requested, orig):
        left, right = args[0], args[1]
        allowed = {"keys": "Keys", "leftkeys": "LeftKeys",
                   "rightkeys": "RightKeys",
                   "leftvariables": "LeftVariables",
                   "rightvariables": "RightVariables",
                   "sortkeys": "SortKeys", "type": "Type",
                   "mergekeys": "MergeKeys"}
        opts = parse_pairs(name, args[2:], allowed)
        if opts is None:
            return orig(it, name, args, requested)
        # D20: a 0x0 key variable is a 0-row key column.
        key_names = None
        if "Keys" in opts:
            key_names = var_spec_names(
                name, left, opts["Keys"], "Keys")
        elif "LeftKeys" not in opts:
            key_names = [nm for nm in left.names
                         if nm in right.names]
        new_left, new_right = left, right
        if key_names:
            def reshape_empty(t, names):
                cols, changed = list(t.cols), False
                for nm in names:
                    if nm in t.names:
                        j = t.names.index(nm)
                        c = cols[j]
                        if type(c) is np.ndarray \
                                and c.shape == (0, 0):
                            cols[j] = c.reshape(0, 1)
                            changed = True
                if not changed:
                    return t
                out = TableArray(list(t.names), cols,
                                 t.rownames, t.rowtimes,
                                 t.time_name)
                if hasattr(t, "dim_names"):
                    out.dim_names = t.dim_names
                return out
            new_left = reshape_empty(left, key_names)
            new_right = reshape_empty(right, key_names)
        # D08: row labels as keys, documented 'Keys','Row' form.
        row_key = False
        if "Keys" in opts:
            row_key = spec_has_row_label(left, opts["Keys"]) \
                and spec_has_row_label(right, opts["Keys"])
        elif "LeftKeys" in opts and "RightKeys" in opts:
            row_key = spec_has_row_label(
                left, opts["LeftKeys"]) and spec_has_row_label(
                right, opts["RightKeys"])
        if not row_key:
            if new_left is left and new_right is right:
                return orig(it, name, args, requested)
            return orig(it, name,
                        [new_left, new_right] + list(args[2:]),
                        requested)
        if left.is_timetable != right.is_timetable:
            err(name, "کلید برچسب سطر دو طرف هم‌نوع باشد")
        if not left.is_timetable and (
                not left.rownames or not right.rownames):
            err(name, "کلید 'Row' نام سطر در هر دو جدول "
                      "می‌خواهد")
        temp = "\x00RowKey1098"
        while temp in left.names or temp in right.names:
            temp += "x"

        def with_temp(t):
            if t.is_timetable:
                col = copy_val(t.rowtimes)
            else:
                col = CellArray([[r] for r in t.rownames])
            out = TableArray(list(t.names) + [temp],
                             list(t.cols) + [col],
                             t.rownames, t.rowtimes,
                             t.time_name)
            if hasattr(t, "dim_names"):
                out.dim_names = t.dim_names
            return out

        def swap_spec(t, spec):
            label = row_label(t)
            text = text_of(spec)
            if text is not None:
                return temp if text == label else spec
            items = text_items(spec)
            return CellArray(
                [[temp if x == label else x
                  for x in items[1]]])

        new_args = [with_temp(new_left), with_temp(new_right)]
        rest = list(args[2:])
        i = 0
        while i < len(rest):
            key = (text_of(rest[i]) or "").strip().lower()
            canon = allowed.get(key)
            val = rest[i + 1]
            if canon == "Keys":
                val = swap_spec(left, val)
            elif canon == "LeftKeys":
                val = swap_spec(left, val)
            elif canon == "RightKeys":
                val = swap_spec(right, val)
            elif canon in ("LeftVariables", "RightVariables") \
                    and type(val) is np.ndarray \
                    and val.dtype == bool:
                # temp variable sits past the original width;
                # keep it so row labels can be recovered
                val = np.concatenate(
                    [val.ravel(order="F"), [True]])
                val = val.reshape(-1, 1)
            new_args += [rest[i], val]
            i += 2
        it._nout_stack.append(3)
        try:
            outs = orig(it, name, new_args, 3)
        finally:
            it._nout_stack.pop()
        outs = list(outs) if isinstance(
            outs, _mr.MultiOut) else [outs]
        out = outs[0]
        ileft = [int(x) for x in
                 np.asarray(outs[1]).ravel(order="F")] \
            if len(outs) > 1 else []
        iright = [int(x) for x in
                  np.asarray(outs[2]).ravel(order="F")] \
            if len(outs) > 2 else []
        drop = [j for j, nm in enumerate(out.names)
                if nm in (temp, temp + "_Tleft",
                          temp + "_Tright")]
        if drop:
            keep = [j for j in range(out.width)
                    if j not in drop]
            out.names = [out.names[j] for j in keep]
            out.cols = [out.cols[j] for j in keep]
        if not out.is_timetable and out.height:
            out.rownames = [
                left.rownames[i - 1] if i > 0
                else right.rownames[j - 1]
                for i, j in zip(ileft, iright)]
        return multi_out(it, outs)

    # ------------------------------------------ D19 unstack fill
    def element_key(col, r):
        if type(col) is np.ndarray:
            v = col[r, 0]
            if col.dtype == bool:
                return ("bool", bool(v))
            z = complex(v)
            if math.isnan(z.real) or math.isnan(z.imag):
                return None
            return ("num", z.real, z.imag)
        v = col.data[r][0]
        if v is None or (isinstance(v, float)
                         and math.isnan(v)):
            return None
        kind = "categorical" \
            if isinstance(col, CategoricalArray) else \
            "string" if isinstance(col, StringArray) else \
            "cell" if isinstance(col, CellArray) else \
            type(col).__name__
        return (kind, v)

    def unstack_fill_missing(args, out):
        result = out[0] if isinstance(out, _mr.MultiOut) \
            else out
        if not isinstance(result, TableArray) \
                or len(args) < 3 \
                or not isinstance(args[0], TableArray):
            return
        t = args[0]
        opts = parse_pairs("unstack", args[3:], {
            "groupingvariables": "GroupingVariables",
            "constantvariables": "ConstantVariables",
            "newdatavariablenames": "NewDataVariableNames",
            "aggregationfunction": "AggregationFunction",
            "variablenamingrule": "VariableNamingRule"})
        if opts is None or "AggregationFunction" in opts:
            return
        data_vars = var_spec_names("unstack", t, args[1])
        ivar = var_spec_names("unstack", t, args[2])
        if not data_vars or not ivar or len(ivar) != 1:
            return
        ivar = ivar[0]
        const_vars = []
        if "ConstantVariables" in opts:
            const_vars = var_spec_names(
                "unstack", t, opts["ConstantVariables"])
            if const_vars is None:
                return
        time_group = False
        if "GroupingVariables" in opts:
            group_vars = var_spec_names(
                "unstack", t, opts["GroupingVariables"])
            if group_vars is None:
                return
        elif t.is_timetable:
            group_vars, time_group = [], True
        else:
            group_vars = [nm for nm in t.names
                          if nm not in data_vars
                          and nm != ivar
                          and nm not in const_vars]
        icol = t.cols[t.names.index(ivar)]
        if isinstance(icol, CategoricalArray):
            levels = [("categorical", c) for c in icol.cats]
        else:
            seen = {}
            for r in range(t.height):
                k = element_key(icol, r)
                if k is not None:
                    seen.setdefault(k, True)
            levels = sorted(seen, key=lambda k: (
                str(k[0]), k[1] if isinstance(
                    k[1], (int, float)) else 0,
                str(k[1])))
        offset = len(group_vars) + len(const_vars)
        if result.width != offset \
                + len(data_vars) * len(levels):
            return
        group_cols = [t.cols[t.names.index(nm)]
                      for nm in group_vars]

        def group_key(r):
            if time_group:
                return ("time", t.rowtimes.data[r][0])
            parts = [element_key(c, r) for c in group_cols]
            if any(p is None for p in parts):
                return None
            return tuple(parts)

        groups, present = [], set()
        for r in range(t.height):
            g = group_key(r)
            if g not in present:
                present.add(g)
                groups.append(g)
        if len(groups) != result.height:
            return
        have = set()
        for r in range(t.height):
            have.add((group_key(r), element_key(icol, r)))
        for d, nm in enumerate(data_vars):
            src = t.cols[t.names.index(nm)]
            if type(src) is not np.ndarray \
                    or src.dtype == bool:
                continue
            for j, level in enumerate(levels):
                col = result.cols[
                    offset + d * len(levels) + j]
                if type(col) is not np.ndarray:
                    continue
                for g, gkey in enumerate(groups):
                    if (gkey, level) not in have:
                        col[g, 0] = np.nan

    # ---------------------------------------------------- sortrows
    def sortrows(it, a):
        if not a or not isinstance(a[0], TableArray):
            return ORIG["sortrows"](it, a)
        t = a[0]
        label = row_label(t)
        # find a row-label key in the vars argument
        vars_arg = None
        rest = list(a[1:])
        pos = 0
        while pos < len(rest):
            arg = rest[pos]
            text = text_of(arg)
            if text is not None and text.strip().lower() in (
                    "missingplacement", "comparisonmethod"):
                pos += 2
                continue
            if text is not None and text.strip().lower() in (
                    "ascend", "descend"):
                pos += 1
                continue
            if vars_arg is None:
                vars_arg = arg
            pos += 1
        names = var_spec_names("sortrows", t, vars_arg) \
            if vars_arg is not None else None
        row_keys = ("RowNames", label)
        if not names or not any(nm in row_keys
                                for nm in names):
            return ORIG["sortrows"](it, a)
        if t.is_timetable:
            err("sortrows",
                "'RowNames' روی timetable نیست؛ بر زمان سطر "
                "مرتب کن: sortrows(TT)")
        if not t.rownames:
            err("sortrows", "جدول نام سطر ندارد")
        keys = []
        for nm in names:
            if nm in row_keys:
                keys.append(("row", None))
            elif nm in t.names:
                keys.append(("var", t.names.index(nm)))
            else:
                err("sortrows",
                    f"متغیر {nm!r} در جدول نیست؛ متغیرها: "
                    + ", ".join(t.names))
        signs, missing, comparison = None, "auto", "auto"
        pos = 0
        while pos < len(rest):
            arg = rest[pos]
            pos += 1
            text = text_of(arg)
            if text is not None and text.strip().lower() in (
                    "missingplacement", "comparisonmethod"):
                value = text_of(rest[pos]) \
                    if pos < len(rest) else None
                if value is None:
                    err("sortrows", f"'{text}' مقدار می‌خواهد")
                if text.strip().lower() == "missingplacement":
                    missing = value.strip().lower()
                else:
                    comparison = value.strip().lower()
                pos += 1
            elif text is not None and text.strip().lower() \
                    in ("ascend", "descend"):
                signs = [text.strip().lower() == "descend"]
            elif isinstance(arg, CellArray) and arg.size \
                    and all(
                        (text_of(x) or "").strip().lower()
                        in ("ascend", "descend")
                        for x in arg.flat_column_major()):
                signs = [(text_of(x) or "").strip().lower()
                         == "descend"
                         for x in arg.flat_column_major()]
        if signs is None:
            signs = [False] * len(keys)
        elif len(signs) == 1:
            signs = signs * len(keys)
        elif len(signs) != len(keys):
            err("sortrows", "شمار جهت‌ها با کلیدها نمی‌خواند")

        def cell_key(kind, j, i):
            if kind == "row":
                return t.rownames[i]
            col = t.cols[j]
            if isinstance(col, TableArray):
                err("sortrows",
                    "مرتب‌سازی بر متغیر تودرتو پشتیبانی "
                    "نمی‌شود")
            if isinstance(col, CategoricalArray):
                x = col.data[i][0]
                return None if x is None else \
                    col.cats.index(x) if x in col.cats \
                    else len(col.cats)
            if isinstance(col, (StringArray, DateTimeArray,
                                DurationArray,
                                CalendarDurationArray)):
                x = col.data[i][0]
                return None if x is None or (
                    isinstance(x, float)
                    and math.isnan(x)) else x
            if isinstance(col, CellArray):
                return text_of(col.data[i][0])
            if type(col) is np.ndarray:
                x = col[i, 0]
                if np.iscomplexobj(col):
                    z = complex(x)
                    if math.isnan(z.real) \
                            or math.isnan(z.imag):
                        return None
                    if comparison in ("abs", "auto"):
                        phase = float(np.angle(z))
                        return (abs(z),
                                np.pi if phase == -np.pi
                                else phase)
                    return (z.real, z.imag)
                x = float(x)
                if math.isnan(x):
                    return None
                if comparison == "abs":
                    return (abs(x), 0.0 if x >= 0 else np.pi)
                return x
            return None

        import functools as _ft

        def compare(r1, r2):
            for (kind, j), descend in zip(keys, signs):
                x = cell_key(kind, j, r1)
                y = cell_key(kind, j, r2)
                if x is None and y is None:
                    continue
                first = _mr._missing_first(descend, missing)
                if x is None:
                    return -1 if first else 1
                if y is None:
                    return 1 if first else -1
                if x != y:
                    hit = -1 if x < y else 1
                    return -hit if descend else hit
            return 0

        order = sorted(range(t.height),
                       key=_ft.cmp_to_key(compare))
        result = like(t, list(t.names),
                      [slice_col(c, order) for c in t.cols],
                      rows=order)
        return multi_out(it, [result, np.array(
            [[float(i + 1)] for i in order]).reshape(-1, 1)])

    # ---------------------------------------------------- issorted
    def issorted(it, a):
        if a and isinstance(a[0], TableArray):
            t = a[0]
            if not t.is_timetable:
                err("issorted",
                    "issorted روی table نیست؛ برای جدول "
                    "issortedrows و برای timetable همین "
                    "issorted بر زمان سطر است")
            extra = [text_of(x) for x in a[1:]]
            if extra and extra != ["rows"]:
                err("issorted",
                    "dim و direction و Name-Value روی "
                    "timetable نیست؛ issortedrows بزن")
            times = [r[0] for r in t.rowtimes.data]
            return logical(all(
                times[i] <= times[i + 1]
                for i in range(len(times) - 1)))
        return ORIG["issorted"](it, a)

    # ------------------------------------------------------ isequal
    def make_isequal(name):
        def run(it, a):
            if any(isinstance(x, TableArray) for x in a):
                if len(a) < 2:
                    err(name, "دست‌کم دو ورودی می‌خواهد")
                ok = all(_mr._isequal_value(
                    a[0], other, name == "isequaln")
                    for other in a[1:])
                return logical(ok)
            return ORIG[name](it, a)
        return run

    # --------------------------------------------------- removevars
    def removevars(it, a):
        if len(a) == 2 and isinstance(a[0], TableArray) \
                and is_selector(a[1]):
            err("removevars",
                "vars در removevars نام، شاخص یا ماسک منطقی "
                "است و vartype نمی‌گیرد؛ زیرجدول را با "
                "T(:,vartype(...)) بردار")
        out = ORIG["removevars"](it, a)
        if a and isinstance(a[0], TableArray):
            fix_zero_width(out, a[0].height)
        return out

    # ---------------------------------------------------- istabular
    def istabular(it, a):
        if len(a) != 1:
            err("istabular", "tf = istabular(x)")
        return logical(isinstance(a[0], TableArray))

    # ---------------------------------------------------- isregular
    def isregular(it, a):
        if a and isinstance(a[0], TableArray):
            if not a[0].is_timetable:
                err("isregular",
                    "isregular روی timetable یا بردار "
                    "datetime/duration است، نه table ساده")
            return ORIG["isregular"](
                it, [a[0].rowtimes] + list(a[1:]))
        return ORIG["isregular"](it, a)

    # -------------------------------------------------- fillmissing
    FILL_METHODS = ("constant", "previous", "next", "nearest",
                    "linear", "spline", "pchip", "makima",
                    "movmean", "movmedian")

    def fillmissing(it, a):
        if not a or not isinstance(a[0], TableArray):
            return ORIG["fillmissing"](it, a)
        t = a[0]
        if len(a) < 2:
            err("fillmissing",
                "F = fillmissing(T, method) روش می‌خواهد")
        method = (text_of(a[1]) or "").strip().lower()
        if method not in FILL_METHODS:
            err("fillmissing", "روش یکی از "
                + " و ".join(FILL_METHODS) + " است")
        rest = list(a[2:])
        const = None
        window = None
        if method == "constant":
            if not rest:
                err("fillmissing",
                    "'constant' مقدار پرکردن می‌خواهد")
            const, rest = rest[0], rest[1:]
        elif method in ("movmean", "movmedian"):
            if not rest:
                err("fillmissing",
                    "روش متحرک پنجره می‌خواهد")
            window, rest = rest[0], rest[1:]
        opts = parse_pairs("fillmissing", rest, {
            "datavariables": "DataVariables",
            "samplepoints": "SamplePoints",
            "endvalues": "EndValues", "maxgap": "MaxGap"})
        if opts is None:
            err("fillmissing",
                "گزینه‌ها DataVariables و SamplePoints و "
                "EndValues و MaxGap است")
        if "DataVariables" in opts:
            data_vars = var_spec_names(
                "fillmissing", t, opts["DataVariables"],
                "DataVariables")
            if data_vars is None:
                err("fillmissing",
                    "DataVariables نام، شاخص، ماسک یا "
                    "vartype است")
        else:
            data_vars = list(t.names)
        sample_points = opts.get("SamplePoints")
        if sample_points is None and t.is_timetable:
            sample_points = np.array(
                [[r[0]] for r in t.rowtimes.data], dtype=float)
        extra = []
        if sample_points is not None:
            extra += ["SamplePoints", sample_points]
        for opt in ("EndValues", "MaxGap"):
            if opt in opts:
                extra += [opt, opts[opt]]

        def orig_fill(col_args):
            it._nout_stack.append(1)
            try:
                return ORIG["fillmissing"](it, col_args)
            finally:
                it._nout_stack.pop()

        def fill_numeric(col):
            args = [col.astype(float), method]
            if method == "constant":
                if type(const) is not np.ndarray \
                        or const.size != 1:
                    err("fillmissing",
                        "مقدار constant برای متغیر عددی "
                        "اسکالر عددی است")
                args.append(const)
            elif window is not None:
                args.append(window)
            return orig_fill(args + extra)

        def fill_text_col(col):
            if method not in ("constant", "previous", "next",
                              "nearest"):
                err("fillmissing",
                    f"روش {method!r} روی متغیر متنی نیست؛ "
                    "'constant' و 'previous' و 'next' و "
                    "'nearest' هست")
            width = col.shape[1]
            rows = [list(r) for r in col.data]
            for j in range(width):
                vals = [rows[i][j] for i in range(len(rows))]
                miss = [v is None or (
                    isinstance(col, CellArray) and v == "")
                    for v in vals]
                for i in range(len(vals)):
                    if not miss[i]:
                        continue
                    if method == "constant":
                        text = text_of(const)
                        if text is None:
                            err("fillmissing",
                                "مقدار constant برای متغیر "
                                "متنی رشته است")
                        vals[i] = text
                    elif method == "previous":
                        prev = [vals[k] for k in range(i)
                                if not miss[k]]
                        if prev:
                            vals[i] = prev[-1]
                    elif method == "next":
                        nxt = [vals[k]
                               for k in range(i + 1, len(vals))
                               if not miss[k]]
                        if nxt:
                            vals[i] = nxt[0]
                    else:
                        prev = [k for k in range(i)
                                if not miss[k]]
                        nxt = [k for k in range(i + 1,
                                                len(vals))
                               if not miss[k]]
                        if prev and nxt:
                            vals[i] = vals[prev[-1]] \
                                if i - prev[-1] < nxt[0] - i \
                                else vals[nxt[0]]
                        elif prev:
                            vals[i] = vals[prev[-1]]
                        elif nxt:
                            vals[i] = vals[nxt[0]]
                for i in range(len(rows)):
                    rows[i][j] = vals[i]
            if isinstance(col, CategoricalArray):
                cats = list(col.cats)
                for row in rows:
                    for v in row:
                        if v is not None and v not in cats:
                            cats.append(v)
                return CategoricalArray(rows, cats,
                                        col.ordinal)
            if isinstance(col, CellArray):
                return CellArray(rows)
            return col._spawn(rows)

        def missing_mask(col):
            if type(col) is np.ndarray:
                if col.dtype == bool:
                    return np.zeros(col.shape, dtype=bool)
                return np.isnan(col.astype(float)) \
                    if col.dtype.kind == "f" else \
                    np.zeros(col.shape, dtype=bool)
            if isinstance(col, (StringArray,
                                CategoricalArray)):
                return np.array(
                    [[v is None for v in row]
                     for row in col.data], dtype=bool) \
                    .reshape(col.shape)
            if isinstance(col, (DateTimeArray,
                                DurationArray)):
                return np.array(
                    [[v is None or (isinstance(v, float)
                                    and math.isnan(v))
                      for v in row] for row in col.data],
                    dtype=bool).reshape(col.shape)
            if isinstance(col, CellArray):
                return np.array(
                    [[v is None or v == "" for v in row]
                     for row in col.data], dtype=bool) \
                    .reshape(col.shape)
            return np.zeros((t.height, 1), dtype=bool)

        cols, tf_cols = [], []
        for nm, col in zip(t.names, t.cols):
            if nm not in data_vars:
                cols.append(copy_val(col))
                tf_cols.append(np.zeros(
                    (t.height, col.shape[1]
                     if not isinstance(col, TableArray)
                     else 1), dtype=bool))
                continue
            before = missing_mask(col)
            if isinstance(col, TableArray):
                sub_args = [col, method]
                if method == "constant":
                    sub_args.append(const)
                elif window is not None:
                    sub_args.append(window)
                it._nout_stack.append(1)
                try:
                    filled = fillmissing(it, sub_args)
                finally:
                    it._nout_stack.pop()
                cols.append(filled)
                tf_cols.append(np.zeros((t.height, 1),
                                        dtype=bool))
            elif type(col) is np.ndarray \
                    and col.dtype != bool:
                filled = fill_numeric(col)
                cols.append(filled)
                tf_cols.append(before
                               & ~np.isnan(filled))
            elif isinstance(col, (DateTimeArray,
                                  DurationArray)):
                vals = np.array(
                    [[float(v) for v in row]
                     for row in col.data], dtype=float) \
                    .reshape(col.shape)
                filled = fill_numeric(vals)
                cols.append(col._spawn(
                    [[float(x) for x in row]
                     for row in filled]))
                tf_cols.append(before & ~np.isnan(filled))
            elif isinstance(col, (StringArray,
                                  CategoricalArray,
                                  CellArray)):
                filled = fill_text_col(col)
                cols.append(filled)
                tf_cols.append(before
                               & ~missing_mask(filled))
            else:
                cols.append(copy_val(col))
                tf_cols.append(np.zeros(
                    (t.height, 1), dtype=bool))
        out = like(t, list(t.names), cols)
        tf = like(t, list(t.names), tf_cols)
        return multi_out(it, [out, tf])

    # ------------------------------------------------------- retime
    AGG_METHODS = ("mean", "sum", "prod", "min", "max",
                   "count", "firstvalue", "lastvalue")
    INTERP_METHODS = ("linear", "spline", "pchip", "makima",
                      "previous", "next", "nearest",
                      "fillwithmissing", "fillwithconstant")
    PREDEFINED = ("secondly", "minutely", "hourly", "daily",
                  "weekly", "monthly", "quarterly", "yearly")

    def retime_output(tt, names, cols, times):
        rowtimes = tt.rowtimes._spawn([[x] for x in times])
        args = [rowtimes] + list(cols) + [
            "VariableNames", CellArray([list(names)]),
            "DimensionNames", CellArray([dim_names(tt)])]
        return _mr._make_timetable(args)

    def predefined_edges(tt, step):
        times = [r[0] for r in tt.rowtimes.data]
        if not times:
            err("retime", "جدول زمانی خالی است")
        lo, hi = min(times), max(times)
        if isinstance(tt.rowtimes, DurationArray):
            step_days = {"secondly": 1 / 86400,
                         "minutely": 1 / 1440,
                         "hourly": 1 / 24, "daily": 1.0,
                         "weekly": 7.0}.get(step)
            if step_days is None:
                err("retime",
                    f"گام {step!r} برای زمان سطر duration "
                    "نیست")
            start = math.floor(lo / step_days + 1e-9) \
                * step_days
            edges, x = [], start
            while x <= hi + 1e-12 and len(edges) < 200000:
                edges.append(x)
                x += step_days
            return edges, x
        import datetime as _dt
        from_datenum = H["from_datenum"]
        datenum_of = H["datenum_of"]

        def floor_edge(x):
            w = from_datenum(x)
            if step == "secondly":
                w = w.replace(microsecond=0)
            elif step == "minutely":
                w = w.replace(second=0, microsecond=0)
            elif step == "hourly":
                w = w.replace(minute=0, second=0,
                              microsecond=0)
            elif step == "daily":
                w = w.replace(hour=0, minute=0, second=0,
                              microsecond=0)
            elif step == "weekly":
                w = w.replace(hour=0, minute=0, second=0,
                              microsecond=0) - _dt.timedelta(
                    days=(w.weekday() + 1) % 7)
            elif step == "monthly":
                w = w.replace(day=1, hour=0, minute=0,
                              second=0, microsecond=0)
            elif step == "quarterly":
                w = w.replace(month=3 * ((w.month - 1) // 3)
                              + 1, day=1, hour=0, minute=0,
                              second=0, microsecond=0)
            else:
                w = w.replace(month=1, day=1, hour=0,
                              minute=0, second=0,
                              microsecond=0)
            return w

        def advance(w):
            if step == "secondly":
                return w + _dt.timedelta(seconds=1)
            if step == "minutely":
                return w + _dt.timedelta(minutes=1)
            if step == "hourly":
                return w + _dt.timedelta(hours=1)
            if step == "daily":
                return w + _dt.timedelta(days=1)
            if step == "weekly":
                return w + _dt.timedelta(days=7)
            months = {"monthly": 1, "quarterly": 3,
                      "yearly": 12}[step]
            total = (w.year * 12 + w.month - 1) + months
            return w.replace(year=total // 12,
                             month=total % 12 + 1)

        edges, w = [], floor_edge(lo)
        while datenum_of(w) <= hi + 1e-12 \
                and len(edges) < 200000:
            edges.append(datenum_of(w))
            w = advance(w)
        return edges, datenum_of(w)

    def retime(it, a):
        if len(a) < 2 or not isinstance(a[0], TableArray) \
                or not a[0].is_timetable:
            return ORIG["retime"](it, a)
        tt = a[0]
        spec = a[1]
        rest = list(a[2:])
        method, handle = None, None
        if rest and type(rest[0]).__name__ == "FunctionHandle":
            handle, rest = rest[0], rest[1:]
            method = "handle"
        elif rest and text_of(rest[0]) is not None \
                and text_of(rest[0]).strip().lower() in \
                AGG_METHODS + INTERP_METHODS:
            method = text_of(rest[0]).strip().lower()
            rest = rest[1:]
        opts = parse_pairs("retime", rest, {
            "timestep": "TimeStep", "samplerate": "SampleRate",
            "constant": "Constant",
            "includededge": "IncludedEdge"})
        if opts is None:
            return ORIG["retime"](it, a)
        if method is None:
            method = "fillwithmissing"
        spec_text = (text_of(spec) or "").strip().lower()
        core_form = method in ("linear", "previous", "next",
                               "nearest", "fillwithmissing") \
            and "Constant" not in opts \
            and "IncludedEdge" not in opts \
            and (spec_text == "regular"
                 or isinstance(spec, (DateTimeArray,
                                      DurationArray)))
        if core_form:
            return ORIG["retime"](it, a)
        if method not in AGG_METHODS + INTERP_METHODS \
                and method != "handle":
            err("retime", f"روش {method!r} شناخته نیست")
        # sort rows by time for every computation here; the
        # output grid is sorted regardless of input order
        times = [r[0] for r in tt.rowtimes.data]
        order = sorted(range(len(times)),
                       key=lambda i: times[i])
        if order != list(range(len(times))):
            tt = like(tt, list(tt.names),
                      [slice_col(c, order) for c in tt.cols],
                      rows=order)
            times = [times[i] for i in order]
        # edges / grid
        if spec_text in PREDEFINED:
            edges, boundary = predefined_edges(tt, spec_text)
        elif spec_text == "regular":
            if "TimeStep" in opts:
                step = opts["TimeStep"]
                if not isinstance(step, DurationArray) \
                        or step.size != 1:
                    err("retime",
                        "'TimeStep' یک duration اسکالر است")
                dt = float(step.data[0][0])
            elif "SampleRate" in opts:
                rate = opts["SampleRate"]
                if type(rate) is not np.ndarray \
                        or rate.size != 1 \
                        or float(rate.ravel()[0]) <= 0:
                    err("retime", "'SampleRate' عدد مثبت است")
                dt = 1.0 / (float(rate.ravel()[0]) * 86400.0)
            else:
                err("retime",
                    "'regular' گام می‌خواهد: retime(TT,"
                    "'regular',method,'TimeStep',hours(1))")
            if not math.isfinite(dt) or dt <= 0:
                err("retime", "گام مثبت باشد")
            if not times:
                err("retime", "جدول زمانی خالی است")
            edges, x = [], times[0]
            while x <= times[-1] + 1e-12 \
                    and len(edges) < 200000:
                edges.append(x)
                x += dt
            boundary = x
        elif isinstance(spec, (DateTimeArray, DurationArray)):
            if type(spec) is not type(tt.rowtimes):
                err("retime",
                    "زمان‌های تازه هم‌نوع زمان سطرها باشند")
            edges = [float(x)
                     for x in spec.flat_column_major()]
            if any(edges[i] > edges[i + 1]
                   for i in range(len(edges) - 1)):
                err("retime", "newTimes صعودی مرتب باشد")
            boundary = math.inf
        elif spec_text:
            err("retime",
                f"گام {spec_text!r} شناخته نیست؛ گام‌ها: "
                + " و ".join(PREDEFINED)
                + " و 'regular'")
        else:
            return ORIG["retime"](it, a)
        if method in INTERP_METHODS:
            return retime_interp(it, tt, edges, method, opts)
        return retime_aggregate(
            it, tt, times, edges, boundary, method, handle,
            opts)

    def retime_interp(it, tt, grid, method, opts):
        grid_times = tt.rowtimes._spawn([[x] for x in grid])
        if method in ("linear", "previous", "next",
                      "nearest", "fillwithmissing"):
            return ORIG["retime"](
                it, [tt, grid_times, method])
        if method == "fillwithconstant":
            out = ORIG["retime"](
                it, [tt, grid_times, "fillwithmissing"])
            constant = opts.get("Constant",
                                np.array([[0.0]]))
            cols = []
            for col in out.cols:
                if type(col) is np.ndarray \
                        and type(constant) is np.ndarray \
                        and constant.size == 1:
                    filled = col.copy()
                    mask = np.isnan(filled.astype(float)) \
                        if filled.dtype.kind == "f" \
                        else np.zeros(filled.shape, bool)
                    filled[mask] = constant.ravel()[0]
                    cols.append(filled)
                elif isinstance(col, (StringArray,
                                      CategoricalArray)) \
                        and text_of(constant) is not None:
                    cols.append(col._spawn(
                        [[text_of(constant) if v is None
                          else v for v in row]
                         for row in col.data])
                        if isinstance(col, StringArray)
                        else CategoricalArray(
                            [[text_of(constant) if v is None
                              else v for v in row]
                             for row in col.data],
                            col.cats, col.ordinal))
                else:
                    cols.append(col)
            return retime_output(tt, out.names, cols, grid)
        # spline / pchip / makima on numeric-like variables;
        # other variables fill with missing, as linear does
        old = [r[0] for r in tt.rowtimes.data]
        dedup = {}
        for i, x in enumerate(old):
            dedup[x] = i
        xs = sorted(dedup)
        rows = [dedup[x] for x in xs]
        cols = []
        for col in tt.cols:
            if type(col) is np.ndarray \
                    and col.dtype != bool:
                parts = [interp_curve(
                    method, xs,
                    [float(col[r, j]) for r in rows], grid)
                    for j in range(col.shape[1])]
                cols.append(np.array(parts).T.reshape(
                    len(grid), col.shape[1]))
            elif isinstance(col, (DateTimeArray,
                                  DurationArray)):
                parts = [interp_curve(
                    method, xs,
                    [float(col.data[r][j]) for r in rows],
                    grid) for j in range(col.shape[1])]
                cols.append(col._spawn(
                    [[float(parts[j][i])
                      for j in range(col.shape[1])]
                     for i in range(len(grid))]))
            elif isinstance(col, StringArray):
                cols.append(StringArray(
                    [[None] * col.shape[1] for _ in grid]))
            elif isinstance(col, CellArray):
                cols.append(CellArray(
                    [[_mr._empty_array()] * col.shape[1]
                     for _ in grid]))
            else:
                err("retime",
                    f"روش {method!r} روی این متغیر نیست")
        return retime_output(tt, tt.names, cols, grid)

    def interp_curve(method, xk, yk, xq):
        xk = np.asarray(xk, dtype=float)
        yk = np.asarray(yk, dtype=float)
        xq = np.asarray(xq, dtype=float)
        out = np.full(len(xq), np.nan)
        inside = (xq >= xk[0]) & (xq <= xk[-1]) \
            if len(xk) else np.zeros(len(xq), bool)
        if not inside.any() or len(xk) == 0:
            return out
        if len(xk) == 1:
            out[inside] = yk[0]
            return out
        if method == "pchip" or len(xk) == 2:
            fn = H["lazy_attr"](
                "scipy.interpolate", "PchipInterpolator")(
                xk, yk, extrapolate=False)
            out[inside] = fn(xq[inside])
            return out
        if method == "spline":
            fn = H["lazy_attr"](
                "scipy.interpolate", "CubicSpline")(
                xk, yk, bc_type="not-a-knot",
                extrapolate=False)
            out[inside] = fn(xq[inside])
            return out
        # makima: modified Akima derivatives
        m = np.diff(yk) / np.diff(xk)
        if len(m) > 1:
            me = np.concatenate(
                ([3 * m[0] - 2 * m[1], 2 * m[0] - m[1]], m,
                 [2 * m[-1] - m[-2], 3 * m[-1] - 2 * m[-2]]))
        else:
            me = np.concatenate(([m[0], m[0]], m,
                                 [m[0], m[0]]))
        w1 = np.abs(me[3:] - me[2:-1]) \
            + np.abs(me[3:] + me[2:-1]) / 2
        w2 = np.abs(me[1:-2] - me[:-3]) \
            + np.abs(me[1:-2] + me[:-3]) / 2
        den = w1 + w2
        deriv = np.where(
            den == 0, (me[1:-2] + me[2:-1]) / 2,
            (w1 * me[1:-2] + w2 * me[2:-1])
            / np.where(den == 0, 1, den))
        fn = H["lazy_attr"](
            "scipy.interpolate", "CubicHermiteSpline")(
            xk, yk, deriv, extrapolate=False)
        out[inside] = fn(xq[inside])
        return out

    def retime_aggregate(it, tt, times, edges, boundary,
                         method, handle, opts):
        edge_side = (text_of(opts.get("IncludedEdge"))
                     or "left").strip().lower()
        if edge_side not in ("left", "right"):
            err("retime",
                "'IncludedEdge' یکی از 'left' و 'right' است")
        import bisect
        bins = [[] for _ in edges]
        for i, x in enumerate(times):
            if edge_side == "left":
                k = bisect.bisect_right(edges, x) - 1
                if k < 0 or x >= boundary:
                    continue
            else:
                k = bisect.bisect_left(edges, x)
                if k >= len(edges):
                    continue
                if k == 0:
                    step = edges[1] - edges[0] \
                        if len(edges) > 1 else math.inf
                    if x <= edges[0] - step:
                        continue
            bins[k].append(i)
        cols = [aggregate_column(
            it, col, bins, method, handle)
            for col in tt.cols]
        return retime_output(tt, tt.names, cols, edges)

    def aggregate_column(it, col, bins, method, handle):
        if handle is not None:
            values = []
            for rows in bins:
                piece = slice_col(col, rows)
                it._nout_stack.append(1)
                try:
                    out = it.call_handle(handle, [piece], 1)
                finally:
                    it._nout_stack.pop()
                values.append(out)
            if all(type(v) is np.ndarray and v.size == 1
                   for v in values):
                return np.array(
                    [[float(np.asarray(v).ravel()[0])]
                     for v in values]).reshape(-1, 1)
            err("retime",
                "دستگیرهٔ تجمیع اسکالر عددی برگرداند")
        if type(col) is np.ndarray and col.dtype == bool:
            if method in ("sum", "mean", "count"):
                return aggregate_numeric(
                    col.astype(float), bins, method)
            if method in ("min", "max", "firstvalue",
                          "lastvalue"):
                rows = []
                for idx in bins:
                    if not idx:
                        rows.append([False] * col.shape[1])
                    elif method == "firstvalue":
                        rows.append([bool(v)
                                     for v in col[idx[0]]])
                    elif method == "lastvalue":
                        rows.append([bool(v)
                                     for v in col[idx[-1]]])
                    else:
                        fn = np.min if method == "min" \
                            else np.max
                        rows.append([bool(v) for v in
                                     fn(col[idx], axis=0)])
                return np.array(rows, dtype=bool).reshape(
                    len(bins), col.shape[1])
            err("retime", f"روش {method!r} روی logical نیست")
        if type(col) is np.ndarray:
            return aggregate_numeric(
                col.astype(complex)
                if np.iscomplexobj(col) else col.astype(float),
                bins, method)
        if isinstance(col, (DateTimeArray, DurationArray)):
            if method in ("sum", "prod") and isinstance(
                    col, DateTimeArray):
                err("retime",
                    f"روش {method!r} روی datetime نیست")
            if method == "prod":
                err("retime", "'prod' روی duration نیست")
            vals = np.array(
                [[float(v) for v in row] for row in col.data],
                dtype=float).reshape(col.shape)
            agg = aggregate_numeric(vals, bins, method)
            if method == "count":
                return agg
            return col._spawn(
                [[float(x) for x in row] for row in agg])
        if isinstance(col, (StringArray, CategoricalArray,
                            CellArray)):
            if method == "count":
                return np.array(
                    [[float(sum(
                        1 for r in idx
                        if col.data[r][0] is not None))]
                     for idx in bins]).reshape(-1, 1)
            if method not in ("firstvalue", "lastvalue"):
                err("retime",
                    f"روش {method!r} روی متغیر متنی نیست؛ "
                    "'firstvalue' و 'lastvalue' و 'count' "
                    "هست")
            rows = []
            for idx in bins:
                if not idx:
                    rows.append([None] * col.shape[1])
                else:
                    src = idx[0] if method == "firstvalue" \
                        else idx[-1]
                    rows.append(list(col.data[src]))
            if isinstance(col, CategoricalArray):
                return CategoricalArray(rows, col.cats,
                                        col.ordinal)
            if isinstance(col, CellArray):
                return CellArray(rows)
            return col._spawn(rows)
        err("retime", "تجمیع این نوع متغیر پشتیبانی نمی‌شود")

    def aggregate_numeric(vals, bins, method):
        width = vals.shape[1]
        out = np.full((len(bins), width), np.nan,
                      dtype=complex if np.iscomplexobj(vals)
                      else float)
        for k, idx in enumerate(bins):
            if method == "count":
                out[k] = [float(sum(
                    1 for r in idx
                    if not np.isnan(vals[r, j].real
                                    if np.iscomplexobj(vals)
                                    else vals[r, j])))
                    for j in range(width)]
                continue
            if not idx:
                if method == "sum":
                    out[k] = 0.0
                elif method == "prod":
                    out[k] = 1.0
                continue
            piece = vals[idx]
            if method == "mean":
                out[k] = np.mean(piece, axis=0)
            elif method == "sum":
                out[k] = np.sum(piece, axis=0)
            elif method == "prod":
                out[k] = np.prod(piece, axis=0)
            elif method == "min":
                out[k] = np.min(piece, axis=0) \
                    if not np.iscomplexobj(vals) else [
                    piece[np.argmin(np.abs(piece[:, j])), j]
                    for j in range(width)]
            elif method == "max":
                out[k] = np.max(piece, axis=0) \
                    if not np.iscomplexobj(vals) else [
                    piece[np.argmax(np.abs(piece[:, j])), j]
                    for j in range(width)]
            elif method == "firstvalue":
                out[k] = piece[0]
            elif method == "lastvalue":
                out[k] = piece[-1]
        return out

    install_patches()

    def entry(fn, help_text, arity, cat=None):
        return (fn, help_text, arity, cat or CAT)

    return {
        "sortrows": entry(
            sortrows,
            "B = sortrows(A) یا [B,I] = sortrows(T,'RowNames')\n"
            "سطرها را مرتب می‌کند؛ روی جدول با متغیرها و جهت "
            "هر یک و MissingPlacement، و با 'RowNames' یا نام "
            "بُعد سطر بر نام سطرها؛ روی timetable بر زمان "
            "سطرها.\nمثال: T = table([1;2], [3;4], 'VariableNames', {'A','B'}, 'RowNames', {'r1','r2'}); B = sortrows(T,'RowNames','descend')",
            (-1, 2), CATEGORY.get("sortrows")),
        "retime": entry(
            retime,
            "TT2 = retime(TT,newTimes,method) یا "
            "retime(TT,'daily','mean')\n"
            "timetable را روی زمان‌های تازه بازنمونه یا در "
            "binهای زمانی تجمیع می‌کند: روش‌های درون‌یابی "
            "linear/spline/pchip/makima/previous/next/nearest/"
            "fillwithmissing/fillwithconstant و تجمیعی "
            "mean/sum/prod/min/max/count/firstvalue/lastvalue "
            "یا دستگیرهٔ تابع؛ گام ازپیش‌تعریف‌شده secondly تا "
            "yearly و 'regular' با TimeStep/SampleRate و "
            "IncludedEdge.\n"
            "مثال: TT = timetable(datetime(2026,1,1) + days([0;1]), [10;20]); TT2 = retime(TT,'daily','sum')",
            (-1, 1)),
        "fillmissing": entry(
            fillmissing,
            "[F,TF] = fillmissing(T,method) یا "
            "fillmissing(x,'linear')\n"
            "مقدارهای گمشده را پر می‌کند؛ روی table/timetable "
            "هر متغیر (یا DataVariables) با همان روش و در "
            "timetable با SamplePoints زمان سطرها؛ TF جدول "
            "منطقی جای‌های پرشده است.\n"
            "مثال: T = table([1;2], [3;4], 'VariableNames', {'A','B'}, 'RowNames', {'r1','r2'}); F = fillmissing(T,'previous')",
            (-1, 2), CATEGORY.get("fillmissing")),
        "isregular": entry(
            isregular,
            "[tf,dt] = isregular(TT) یا isregular(D,unit)\n"
            "آیا زمان سطرهای timetable (یا بردار "
            "datetime/duration) گام یکتا و یکنواست؛ dt همان "
            "گام است (NaN اگر نامنظم).\n"
            "مثال: TT = timetable(datetime(2026,1,1) + days([0;1]), [10;20]); tf = isregular(TT)",
            (-1, 2), CATEGORY.get("isregular")),
        "issorted": entry(
            issorted,
            "TF = issorted(A) یا issorted(TT)\n"
            "آیا عناصر آرایه صعودی مرتب‌اند؛ روی timetable "
            "زمان سطرها سنجیده می‌شود (روی table ساده نیست، "
            "issortedrows بزن).\nمثال: TT = timetable(datetime(2026,1,1) + days([0;1]), [10;20]); TF = issorted(TT)",
            (-1, 1), CATEGORY.get("issorted")),
        "isequal": entry(
            make_isequal("isequal"),
            "tf = isequal(A,B,...)\n"
            "برابری اندازه و کلاس و مقدار؛ روی table/"
            "timetable نام متغیر و سطر و زمان سطر و محتوا "
            "سنجیده می‌شود و NaN نابرابر است.\n"
            "مثال: T = table([1;2], [3;4], 'VariableNames', {'A','B'}, 'RowNames', {'r1','r2'}); tf = isequal(T,T)",
            (-1, 1), CATEGORY.get("isequal")),
        "isequaln": entry(
            make_isequal("isequaln"),
            "tf = isequaln(A,B,...)\n"
            "مثل isequal ولی NaNها برابر شمرده می‌شوند.\n"
            "مثال: T = table([1;2], [3;4], 'VariableNames', {'A','B'}, 'RowNames', {'r1','r2'}); tf = isequaln(T,T)",
            (-1, 1), CATEGORY.get("isequaln")),
        "removevars": entry(
            removevars,
            "T2 = removevars(T,vars)\n"
            "متغیرهای نام‌برده (نام، شاخص یا ماسک منطقی) را "
            "حذف می‌کند؛ حذف همهٔ متغیرها ارتفاع را نگه "
            "می‌دارد.\nمثال: T = table([1;2], [3;4], 'VariableNames', {'A','B'}, 'RowNames', {'r1','r2'}); T2 = removevars(T,'A')",
            (2, 1)),
        "istabular": entry(
            istabular,
            "tf = istabular(x)\n"
            "آیا x جدول یا timetable است.\n"
            "مثال: T = table([1;2], [3;4], 'VariableNames', {'A','B'}, 'RowNames', {'r1','r2'}); tf = istabular(T)",
            (1, 1)),
    }
