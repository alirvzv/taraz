"""Plan-2 step 241 (Lane 1): the groupbins argument in
groupcounts / grouptransform / groupfilter.

There is no standalone groupbins function in MATLAB, and
none is invented here: groupbins is the binning-scheme
argument of the group* functions (MathWorks groupsummary /
groupcounts / grouptransform / groupfilter pages), one of
"none", a vector of bin edges, a positive integer number of
equally spaced bins, a time length or time-unit name for
datetime/duration grouping variables, or a cell array of
schemes, one per grouping variable.  Bins are
[edges(i), edges(i+1)) with the last bin closed on the
right; 'IncludedEdge','right' (only with groupbins) makes
them (edges(i), edges(i+1)] with the first bin closed.
groupsummary took the argument from step 189; the other
three still rejected it by name (groupcounts took no second
argument at all, grouptransform step 185 and groupfilter
step 213 rejected groupbins).  This module closes that:

- [B,BG,BP] = groupcounts(A[,groupbins][,Name,Value]) array
  form (A a vector, a matrix whose columns are grouping
  variables, or a cell array of grouping vectors: numeric,
  logical, string, cellstr, categorical) and
  G = groupcounts(T,groupvars[,groupbins][,Name,Value])
  table form (groupvars by name, index or logical mask;
  binned variables come back as ordinal categorical
  disc_<var> (<unit>_<var> for a time unit, step 1468),
  then GroupCount and Percent).  Groups are
  sorted combinations; 'IncludeMissingGroups' defaults true
  (NaN / <undefined> / outside-bin rows are one missing
  group, last), 'IncludeEmptyGroups' defaults false (empty
  bins, unrepresented categorical/logical values and
  unrepresented combinations are suppressed).  BP/Percent
  is 100*count/rows.  The pre-241 dialect is kept: a numeric
  row vector and a cellstr row count their elements, and
  [counts, groups] keeps its old meaning.
- B = grouptransform(A,groupvars,[groupbins,]method
  [,'ReplaceValues',tf][,'IncludedEdge',edge]): the step-185
  array form and methods, groups now bins when groupbins is
  given; [B,BG] returns the per-row grouping values (ordinal
  categorical bin labels when binned).  NaN / outside-bin
  rows form one group, as NaN grouping rows already did.
  Table input still rejects by name (step-185 remainder).
- groupfilter(T,groupvars,[groupbins,]method[,datavars]
  [,'IncludedEdge',edge]) and the array form
  [B,BG] = groupfilter(A,groupvars,[groupbins,]method
  [,'IncludedEdge',edge]): the step-213 semantics, groups
  now bins when groupbins is given; BG carries the bin
  labels of the kept rows.  NaN / outside-bin rows belong to
  no group and are dropped, as missing rows already were.

Rejected by name, never approximated: bins on a text or
categorical grouping variable, a cell of schemes whose
length is not the number of grouping variables (several
schemes on one variable, R2025b, included), pattern /
vartype / function-handle variable selectors in
groupcounts, timetable input to grouptransform
(groupcounts takes a timetable since step 1468 and
groupfilter keeps its step-213 timetable support), and a
standalone groupbins(...) call, which stays undefined
exactly as in MATLAB -- discretize(x,edges,'categorical')
is the documented way to bin a vector.

Witness: test_compat241.py -- 12 of 15 guard tests red
before (the 3 green were the plain-form and rejection
assertions), green after; the table example is the
MathWorks groupcounts page's own (ItemsSold binned by
[0 4 8 12 16]: [4,8) 3 30%, [8,12) 4 40%, [12,16] 3 30%).
Builtins +0 (three contracts widened, no name added).
"""
import itertools
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    as_array = H["as_array"]
    multi_out = H["multi_out"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    CategoricalArray = H["CategoricalArray"]
    TableArray = H["TableArray"]
    # غلام (گام ۱۴۶۴، X27): نوع‌های زمانی برای گروه‌بندی
    # datetime/duration در groupfilter و خویشانش لازم‌اند
    DateTimeArray = H["DateTimeArray"]
    DurationArray = H["DurationArray"]
    import mr as _mr
    CAT = "آمار و احتمال"
    TIME_UNITS = ("second", "minute", "hour", "day", "week",
                  "month", "quarter", "year", "decade",
                  "century", "secondofminute", "minuteofhour",
                  "hourofday", "dayofweek", "dayname",
                  "dayofmonth", "dayofyear", "weekofmonth",
                  "weekofyear", "monthname", "monthofyear",
                  "quarterofyear")
    OPTIONS = ("IncludeMissingGroups", "IncludeEmptyGroups",
               "IncludedEdge")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def is_handle(v):
        return type(v).__name__ == "FunctionHandle"

    def numeric(name, arg, what):
        if isinstance(arg, TableArray) or is_handle(arg) or \
                text_of(arg) is not None or isinstance(
                    arg, (CellArray, StringArray,
                          CategoricalArray)):
            err(name, f"{what} آرایهٔ عددی حقیقی است")
        try:
            a = np.asarray(as_array(arg))
        except EvalError:
            raise
        except Exception:
            err(name, f"{what} آرایهٔ عددی حقیقی است")
        if a.dtype.kind not in "biuf":
            err(name, f"{what} آرایهٔ عددی حقیقی است؛ مختلط و "
                      "datetime/duration پشتیبانی نمی‌شود")
        return a

    # ---------- grouping specs (step-189 shape) ----------
    # dict(kind, vals, domain, cats, ordinal, name, binned);
    # vals holds one key per row or None for missing.
    def spec_numeric(vals, logical=False, name=None):
        vals = [None if (isinstance(v, float) and math.isnan(v))
                else v for v in vals]
        domain = [False, True] if logical else sorted(
            {v for v in vals if v is not None})
        return {"kind": "logical" if logical else "numeric",
                "vals": vals, "domain": domain, "name": name,
                "binned": False}

    def spec_text(vals, kind, name=None):
        return {"kind": kind, "vals": list(vals),
                "domain": sorted({v for v in vals
                                   if v is not None}),
                "name": name, "binned": False}

    def spec_categorical(vals, cats, ordinal, name=None,
                         binned=False):
        return {"kind": "categorical", "vals": list(vals),
                "domain": list(cats), "cats": list(cats),
                "ordinal": ordinal, "name": name,
                "binned": binned}

    def column_spec(name, arg, n, var_name=None):
        """One grouping vector of length n -> spec, else None."""
        if isinstance(arg, CategoricalArray):
            if arg.size == n and min(arg.shape) == 1:
                return spec_categorical(
                    arg.flat_column_major(), list(arg.cats),
                    arg.ordinal, var_name)
            return None
        if isinstance(arg, StringArray):
            if arg.size == n and min(arg.shape) == 1:
                return spec_text(arg.flat_column_major(),
                                 "string", var_name)
            return None
        if isinstance(arg, CellArray):
            items = arg.flat_column_major()
            if len(items) == n and all(
                    text_of(v) is not None for v in items):
                return spec_text([text_of(v) for v in items],
                                 "cellstr", var_name)
            return None
        if text_of(arg) is not None or is_handle(arg):
            return None
        # غلام (گام ۱۴۶۴، X27): متغیر گروه‌بندی datetime و
        # duration با کلید سریالی (روز) گروه می‌شود؛ قالب
        # نگه داشته می‌شود تا BG همان نوع را برگرداند
        if isinstance(arg, (DateTimeArray, DurationArray)):
            if arg.size == n and min(arg.shape) == 1:
                vals = [None if (isinstance(row[0], float)
                                 and math.isnan(row[0]))
                        else float(row[0])
                        for row in arg.data]
                return {"kind": "datetime"
                        if isinstance(arg, DateTimeArray)
                        else "duration",
                        "vals": vals,
                        "domain": sorted(
                            {v for v in vals
                             if v is not None}),
                        "name": var_name, "binned": False,
                        "template": arg}
            return None
        # غلام (گام ۱۴۶۴): منطقی پیش از numeric دیده می‌شود،
        # چون as_array آن را double می‌کند و kind گم می‌شد
        if type(arg) is np.ndarray and arg.dtype == bool:
            if arg.size == n and min(arg.shape) == 1:
                return spec_numeric(
                    [bool(v) for v in arg.ravel(order="F")],
                    True, var_name)
            return None
        a = numeric(name, arg, "متغیر گروه‌بندی")
        if a.size == n and min(a.shape) == 1:
            return spec_numeric(
                [float(v) for v in a.ravel()], False,
                var_name)
        return None

    def grouping_specs(name, arg, n):
        one = column_spec(name, arg, n)
        if one is not None:
            return [one]
        specs = []
        if isinstance(arg, CellArray):
            for item in arg.flat_column_major():
                spec = column_spec(name, item, n)
                if spec is not None:
                    specs.append(spec)
                    continue
                a = numeric(name, item, "متغیر گروه‌بندی")
                if a.ndim == 2 and a.shape[0] == n:
                    for c in range(a.shape[1]):
                        specs.append(column_spec(
                            name, a[:, [c]], n))
                    continue
                err(name, "هر متغیر گروه‌بندی بردار ستونی به "
                          "طول سطرهای داده است")
            if not specs:
                err(name, "متغیر گروه‌بندی خالی است")
            return specs
        if isinstance(arg, (StringArray, CategoricalArray)):
            if arg.shape[0] != n:
                err(name, "متغیر گروه‌بندی به شمار سطرهای "
                          "داده سطر دارد")
            for c in range(arg.shape[1]):
                col = [arg.data[r][c] for r in range(n)]
                if isinstance(arg, CategoricalArray):
                    specs.append(spec_categorical(
                        col, list(arg.cats), arg.ordinal))
                else:
                    specs.append(spec_text(col, "string"))
            return specs
        a = numeric(name, arg, "متغیر گروه‌بندی")
        if a.ndim == 2 and a.shape[0] == n:
            for c in range(a.shape[1]):
                specs.append(column_spec(name, a[:, [c]], n))
            return specs
        err(name, "متغیر گروه‌بندی بردار ستونی یا ماتریس یا "
                  "سلولی از بردارهاست")

    # ---------- groupbins ----------
    def is_bins(arg):
        t = text_of(arg)
        if t is not None:
            return t.strip().lower() in ("none",) + TIME_UNITS
        if is_handle(arg):
            return False
        if isinstance(arg, CellArray):
            items = arg.flat_column_major()
            return bool(items) and all(is_bins(v)
                                       for v in items)
        if isinstance(arg, (StringArray, CategoricalArray,
                            TableArray)):
            return False
        # غلام (گام ۱۴۶۴، X27): پهنای duration و لبه‌های
        # datetime/duration هم groupbins‌اند
        if isinstance(arg, (DateTimeArray, DurationArray)):
            return arg.size >= 1
        try:
            a = np.asarray(as_array(arg))
        except Exception:
            return False
        return a.dtype.kind in "biuf" and a.size >= 1

    def bin_labels(edges, incl):
        def lab(v):
            if np.isinf(v):
                return "Inf" if v > 0 else "-Inf"
            return f"{float(v):.15g}"
        nb = len(edges) - 1
        out = []
        for j in range(nb):
            lo, hi = lab(edges[j]), lab(edges[j + 1])
            if incl == "left":
                out.append(f"[{lo}, {hi}]" if j == nb - 1
                           else f"[{lo}, {hi})")
            else:
                out.append(f"[{lo}, {hi}]" if j == 0
                           else f"({lo}, {hi}]")
        return out

    # غلام (گام ۱۴۶۴، X27): کلید بازهٔ زمانی یک مقدار
    # سریالی؛ واحدهای تقویمی از آغاز بازه، مؤلفه‌ای‌ها
    # (dayname و خویشان) از مقدار مؤلفهٔ همان واحد
    _FIXED_DAYS = {"second": 1.0 / 86400, "minute": 1.0 / 1440,
                   "hour": 1.0 / 24, "day": 1.0, "week": 7.0}
    _DAY_NAMES = ("Sunday", "Monday", "Tuesday", "Wednesday",
                  "Thursday", "Friday", "Saturday")
    _MONTH_NAMES = ("January", "February", "March", "April",
                    "May", "June", "July", "August",
                    "September", "October", "November",
                    "December")

    def time_bin_key(name, x, unit, is_datetime):
        if x is None:
            return None
        if unit in _FIXED_DAYS and unit != "week":
            scale = 1.0 / _FIXED_DAYS[unit]
            return math.floor(x * scale + 1e-9) / scale
        if unit == "week":
            # غلام (گام ۱۴۶۸): سند week را فقط datetime
            # می‌دهد و year را برای هر دو؛ مثل ۱۸۹
            if not is_datetime:
                err(name, "دسته‌بندی duration با 'week' در "
                          "سند نیست؛ 'second' تا 'day' و "
                          "'year' هست")
            when = _mr._from_datenum(math.floor(x))
            return math.floor(x) - (when.weekday() + 1) % 7
        if unit == "year" and not is_datetime:
            width = 365.2425        # years(1) in days
            return math.floor(x / width + 1e-9) * width
        if not is_datetime:
            err(name, f"دسته‌بندی duration با '{unit}' در "
                      "سند نیست؛ 'second' تا 'day' و "
                      "'year' هست")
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
        # مؤلفه‌ای‌ها: کلید خود مؤلفه است
        if unit == "secondofminute":
            return when.second
        if unit == "minuteofhour":
            return when.minute
        if unit == "hourofday":
            return when.hour
        if unit == "dayofweek":
            return (when.weekday() + 1) % 7 + 1
        if unit == "dayname":
            return _DAY_NAMES[(when.weekday() + 1) % 7]
        if unit == "dayofmonth":
            return when.day
        if unit == "dayofyear":
            return when.timetuple().tm_yday
        if unit == "weekofmonth":
            return (when.day - 1) // 7 + 1
        if unit == "weekofyear":
            return int(when.strftime("%U")) + 1
        if unit == "monthname":
            return _MONTH_NAMES[when.month - 1]
        if unit == "monthofyear":
            return when.month
        if unit == "quarterofyear":
            return (when.month - 1) // 3 + 1
        err(name, f"groupbins زمانی '{unit}' شناخته نیست")

    # غلام (گام ۱۴۶۸): دامنهٔ مؤلفه‌ای‌ها کامل است تا
    # IncludeEmptyGroups همهٔ مقدارهای ممکن را بیاورد و
    # ترتیب dayname/monthname تقویمی است نه الفبایی
    _COMPONENT_DOMAIN = {
        "secondofminute": list(range(60)),
        "minuteofhour": list(range(60)),
        "hourofday": list(range(24)),
        "dayofweek": list(range(1, 8)),
        "dayofmonth": list(range(1, 32)),
        "dayofyear": list(range(1, 367)),
        "weekofmonth": list(range(1, 7)),
        "weekofyear": list(range(1, 55)),
        "monthofyear": list(range(1, 13)),
        "quarterofyear": list(range(1, 5))}

    def next_bin_start(name, start, unit, is_dt):
        if unit in _FIXED_DAYS:
            return start + _FIXED_DAYS[unit]
        if unit == "year" and not is_dt:
            return start + 365.2425
        import datetime as _dtmod
        when = _mr._from_datenum(start)
        months = {"month": 1, "quarter": 3, "year": 12,
                  "decade": 120, "century": 1200}[unit]
        total = when.year * 12 + when.month - 1 + months
        year, month = divmod(total, 12)
        return _mr._datenum_of(_dtmod.datetime(
            year, month + 1, 1))

    def apply_bins(name, spec, bins, incl,
                   include_empty=False):
        t = text_of(bins)
        if t is not None:
            key = t.strip().lower()
            if key == "none":
                return spec
            if key in TIME_UNITS:
                # غلام (گام ۱۴۶۴، X27): واحد وقت بر متغیر
                # زمانی می‌نشیند، نه رد می‌شود
                if spec["kind"] not in ("datetime",
                                        "duration"):
                    err(name, "groupbins زمانی (واحد وقت) "
                              "فقط بر متغیر گروه‌بندی "
                              "datetime/duration می‌نشیند")
                is_dt = spec["kind"] == "datetime"
                vals = [time_bin_key(name, v, key, is_dt)
                        for v in spec["vals"]]
                # غلام (گام ۱۴۶۸): IncludedEdge='right'
                # برچسب لبهٔ راست است، مثل ۱۸۹
                if incl == "right" and key not in \
                        _COMPONENT_DOMAIN and key not in (
                            "dayname", "monthname"):
                    vals = [None if v is None else
                            v if abs(spec["vals"][i] - v)
                            < 1e-9 else next_bin_start(
                                name, v, key, is_dt)
                            for i, v in enumerate(vals)]
                out = dict(spec)
                out["vals"] = vals
                if key in ("dayname", "monthname"):
                    out["domain"] = list(
                        _DAY_NAMES if key == "dayname"
                        else _MONTH_NAMES)
                elif key in _COMPONENT_DOMAIN:
                    out["domain"] = list(
                        _COMPONENT_DOMAIN[key])
                else:
                    present = sorted(
                        {v for v in vals if v is not None})
                    domain = present
                    if include_empty and len(present) > 1:
                        domain = [present[0]]
                        while domain[-1] < present[-1] - 1e-9:
                            if len(domain) > 200000:
                                err(name,
                                    "IncludeEmptyGroups با "
                                    "این واحد وقت بیش از "
                                    "200000 بازه می‌سازد")
                            domain.append(next_bin_start(
                                name, domain[-1], key,
                                is_dt))
                    out["domain"] = domain
                out["binned"] = True
                if spec.get("name"):
                    out["bin_name"] = \
                        f"{key}_{spec['name']}"
                return out
            err(name, "groupbins یکی از 'none'، بردار لبه‌ها "
                      "یا شمار بازه‌هاست")
        # غلام (گام ۱۴۶۴، X27): پهنای duration اسکالر و
        # لبه‌های datetime/duration بر متغیر زمانی
        if isinstance(bins, (DateTimeArray, DurationArray)):
            if spec["kind"] not in ("datetime", "duration"):
                err(name, "groupbins زمانی فقط بر متغیر "
                          "گروه‌بندی datetime/duration "
                          "می‌نشیند")
            edges = [float(row[0]) for row in bins.data]
            if isinstance(bins, DurationArray) \
                    and len(edges) == 1:
                width = edges[0]
                if not width > 0:
                    err(name, "پهنای groupbins مثبت است")
                vals = []
                for v in spec["vals"]:
                    if v is None:
                        vals.append(None)
                        continue
                    start = math.floor(v / width + 1e-9) \
                        * width
                    if incl == "right" and \
                            abs(v - start) > 1e-9:
                        start += width
                    vals.append(start)
                out = dict(spec)
                out["vals"] = vals
                present = sorted(
                    {v for v in vals if v is not None})
                domain = present
                if include_empty and len(present) > 1:
                    domain = [present[0]]
                    while domain[-1] < present[-1] - 1e-9:
                        if len(domain) > 200000:
                            err(name,
                                "IncludeEmptyGroups با این "
                                "پهنا بیش از 200000 بازه "
                                "می‌سازد")
                        domain.append(domain[-1] + width)
                out["domain"] = domain
                out["binned"] = True
                if spec.get("name"):
                    out["bin_name"] = f"disc_{spec['name']}"
                return out
            # لبه‌ها: همان مسیر عددی با کلید سریالی
            bins = np.array([edges], dtype=float)
        if spec["kind"] in ("datetime", "duration"):
            # لبهٔ عددی خام بر زمان معنا ندارد؛ لبهٔ زمانی
            # بالا به آرایه بدل شد و از مسیر عددی می‌گذرد
            if type(bins) is not np.ndarray:
                err(name, "groupbins متغیر زمانی واحد وقت، "
                          "پهنای duration یا لبه‌های "
                          "datetime/duration است")
            spec = dict(spec)
            spec["kind"] = "numeric"
            out = apply_bins(name, spec, bins, incl,
                             include_empty)
            return out
        if spec["kind"] not in ("numeric", "logical"):
            err(name, "groupbins عددی فقط بر متغیر گروه‌بندی "
                      "عددی می‌نشیند")
        a = numeric(name, bins, "groupbins").astype(float)
        x = np.array([np.nan if v is None else float(v)
                      for v in spec["vals"]])
        if a.size == 1:
            nb = float(a.ravel()[0])
            if not np.isfinite(nb) or nb < 1 or nb != int(nb):
                err(name, "شمار بازه‌های groupbins عدد صحیح "
                          "مثبت است")
            finite = x[np.isfinite(x)]
            if finite.size == 0:
                err(name, "متغیر گروه‌بندی مقدار متناهی ندارد")
            lo, hi = finite.min(), finite.max()
            edges = np.linspace(lo - 0.5, hi + 0.5,
                                int(nb) + 1) if lo == hi \
                else np.linspace(lo, hi, int(nb) + 1)
        else:
            edges = a.ravel()
            if edges.size < 2 or np.isnan(edges).any() or \
                    not bool(np.all(np.diff(edges) > 0)):
                err(name, "لبه‌های groupbins صعودیِ اکید و "
                          "دست‌کم دو تایند")
        labels = bin_labels(edges, incl)
        vals = []
        for v in x:
            idx = None
            if not np.isnan(v):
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
            vals.append(None if idx is None else labels[idx])
        out = spec_categorical(vals, labels, True,
                               spec.get("name"), binned=True)
        if spec.get("name"):
            out["bin_name"] = f"disc_{spec['name']}"
        return out

    def apply_all_bins(name, specs, bins, incl,
                       include_empty=False):
        if bins is None:
            return specs
        if isinstance(bins, CellArray):
            items = bins.flat_column_major()
            if len(items) != len(specs):
                err(name, "groupbins سلولی به شمار متغیرهای "
                          "گروه‌بندی عنصر می‌خواهد (چند طرح "
                          "روی یک متغیر پشتیبانی نمی‌شود)")
            return [apply_bins(name, s, b, incl,
                               include_empty)
                    for s, b in zip(specs, items)]
        return [apply_bins(name, s, bins, incl,
                           include_empty) for s in specs]

    def parse_options(name, rest, have_bins, allowed=OPTIONS):
        opts = H["name_value"](name, rest, list(allowed))
        include_missing, include_empty, incl = True, False, \
            "left"
        for key in ("IncludeMissingGroups",
                    "IncludeEmptyGroups"):
            if key in opts:
                a = numeric(name, opts[key], key)
                if a.size != 1:
                    err(name, f"{key} اسکالر منطقی است")
                if key == "IncludeMissingGroups":
                    include_missing = bool(a.ravel()[0])
                else:
                    include_empty = bool(a.ravel()[0])
        if "IncludedEdge" in opts:
            if not have_bins:
                err(name, "IncludedEdge فقط با groupbins "
                          "می‌آید")
            v = opts["IncludedEdge"]
            if not isinstance(v, str) or \
                    v.strip().lower() not in ("left", "right"):
                err(name, "IncludedEdge یکی از 'left' و "
                          "'right' است")
            incl = v.strip().lower()
        return include_missing, include_empty, incl, opts

    def split_options(rest, allowed=OPTIONS):
        for i, arg in enumerate(rest):
            t = text_of(arg)
            if t is not None and t.strip().lower() in \
                    tuple(o.lower() for o in allowed):
                return rest[:i], rest[i:]
        return rest, []

    def group_rows(specs, n, include_missing, include_empty):
        keys = [tuple(spec["vals"][r] for spec in specs)
                for r in range(n)]
        if not include_missing:
            keys = [k if all(v is not None for v in k) else None
                    for k in keys]
        domains = []
        for spec in specs:
            dom = list(spec["domain"])
            if include_missing and any(
                    v is None for v in spec["vals"]):
                dom = dom + [None]
            domains.append(dom)
        rank = [{v: i for i, v in enumerate(dom)}
                for dom in domains]
        if include_empty:
            combos = list(itertools.product(*domains))
        else:
            combos = sorted(
                {k for k in keys if k is not None},
                key=lambda k: tuple(
                    rank[j][k[j]] for j in range(len(specs))))
        rows_of = [[r for r in range(n) if keys[r] == combo]
                   for combo in combos]
        return combos, rows_of

    def bg_column(spec, vals):
        kind = spec["kind"]
        if kind == "numeric":
            return np.array([[np.nan if v is None else v]
                             for v in vals], dtype=float)
        if kind == "logical":
            return np.array([[bool(v)] for v in vals],
                            dtype=bool)
        if kind == "string":
            return StringArray([[v] for v in vals])
        if kind == "cellstr":
            return CellArray([[v] for v in vals])
        # غلام (گام ۱۴۶۴، X27): BG زمانی همان نوع را دارد؛
        # کلید مؤلفه‌ای رشته‌ای (dayname) categorical و
        # عددی (dayofweek) ستون عددی می‌شود
        if kind in ("datetime", "duration"):
            if any(isinstance(v, str) for v in vals):
                cats = [v for v in spec["domain"]
                        if isinstance(v, str)]
                return CategoricalArray(
                    [[v] for v in vals], cats, False)
            if spec.get("binned") and vals and all(
                    isinstance(v, int) for v in vals
                    if v is not None):
                return np.array(
                    [[np.nan if v is None else float(v)]
                     for v in vals], dtype=float)
            template = spec.get("template")
            if template is not None:
                return template._spawn(
                    [[np.nan if v is None else v]
                     for v in vals])
            return np.array([[np.nan if v is None else v]
                             for v in vals], dtype=float)
        return CategoricalArray([[v] for v in vals],
                                spec["cats"], spec["ordinal"])

    # ---------- groupcounts ----------
    def resolve_vars(name, T, arg, it=None,
                     allow_handle=False, allow_time=False):
        # vartype selector (step 213) and predicate handle
        # (groupfilter) keep working as variable selectors
        type_name = getattr(arg, "type_name", None)
        if type_name is not None and \
                type(arg).__name__ == "VarTypeSelector":
            def matches(col):
                if type_name in ("numeric", "float",
                                 "double"):
                    return type(col) is np.ndarray and \
                        col.dtype != bool
                if type_name == "logical":
                    return type(col) is np.ndarray and \
                        col.dtype == bool
                if type_name == "cellstr":
                    return isinstance(col, CellArray) and all(
                        isinstance(v, str)
                        for row in col.data for v in row)
                if type_name == "cell":
                    return isinstance(col, CellArray)
                return type(col).__name__.lower().startswith(
                    type_name)
            return [i for i, c in enumerate(T.cols)
                    if matches(c)]
        if allow_handle and is_handle(arg):
            idx = []
            for i, col in enumerate(T.cols):
                out = it.call_handle(arg, [col], 1)
                arr = np.asarray(out)
                if arr.dtype != bool or arr.size != 1:
                    err(name, "groupvars دستگیره‌ای است که "
                              "برای هر متغیر یک مقدار منطقی "
                              "برمی‌گرداند")
                if bool(arr.ravel()[0]):
                    idx.append(i)
            return idx
        t = text_of(arg)
        if t is not None:
            # غلام (گام ۱۴۶۸): نام بُعد زمان تایم‌تیبل
            if allow_time and getattr(
                    T, "is_timetable", False) and \
                    t == _mr._table_dimension_names(T)[0]:
                return [-1]
            if t not in T.names:
                err(name, f"groupvars: متغیر '{t}' در جدول "
                          "نیست")
            return [T.names.index(t)]
        if isinstance(arg, (CellArray, StringArray)):
            items = arg.flat_column_major()
            if items and all(text_of(v) is not None
                             for v in items):
                return [resolve_vars(
                    name, T, text_of(v),
                    allow_time=allow_time)[0]
                        for v in items]
            err(name, "groupvars نام متغیر یا سلول نام‌هاست")
        if is_handle(arg):
            err(name, "groupvars با دستگیره و vartype و "
                      "pattern پشتیبانی نمی‌شود؛ نام یا "
                      "شمارهٔ متغیر بده")
        # غلام (گام ۱۴۶۴، X26): بردار منطقی گزینندهٔ متغیر
        # است (false پایانی حذف‌شدنی)؛ پیش از numeric دیده
        # می‌شود چون as_array آن را شمارهٔ متغیر می‌کرد
        if type(arg) is np.ndarray and arg.dtype == bool:
            flat = arg.ravel(order="F")
            if flat.size > len(T.names):
                err(name, "groupvars بردار منطقی به پهنای "
                          "جدول است")
            return [i for i, v in enumerate(flat) if v]
        a = numeric(name, arg, "groupvars")
        flat = a.ravel(order="F")
        idx = []
        for v in flat:
            if v != int(v) or not 1 <= int(v) <= len(T.names):
                err(name, f"groupvars: شمارهٔ متغیر میان 1 و "
                          f"{len(T.names)} است")
            idx.append(int(v) - 1)
        return idx

    def groupcounts(it, a):
        if not a:
            err("groupcounts",
                "[B,BG,BP] = groupcounts(A[,groupbins])")
        if isinstance(a[0], TableArray):
            T = a[0]
            # غلام (گام ۱۴۶۸): تایم‌تیبل هم می‌آید و خروجی
            # جدول است؛ گروه‌بندی با نام بُعد زمان (-1)
            if len(a) < 2:
                err("groupcounts",
                    "G = groupcounts(T, groupvars[,groupbins])")
            group_idx = resolve_vars("groupcounts", T, a[1],
                                     allow_time=True)
            if not group_idx:
                err("groupcounts", "groupvars خالی است")
            specs = []
            for i in group_idx:
                if i == -1:
                    col = T.rowtimes
                    vname = _mr._table_dimension_names(T)[0]
                else:
                    col = T.cols[i]
                    vname = T.names[i]
                spec = column_spec("groupcounts", col,
                                   T.height, vname)
                if spec is None:
                    err("groupcounts",
                        f"متغیر گروه‌بندی '{vname}' بردار "
                        "عددی یا متنی یا رده‌ای تک‌ستونی است")
                specs.append(spec)
            rest, opt_args = split_options(list(a[2:]))
            bins = rest.pop(0) if rest and is_bins(rest[0]) \
                else None
            if rest:
                err("groupcounts", "ورودی اضافی داده شد")
            include_missing, include_empty, incl, _ = \
                parse_options("groupcounts", opt_args,
                              bins is not None)
            specs = apply_all_bins("groupcounts", specs,
                                   bins, incl,
                                   include_empty)
            combos, rows_of = group_rows(
                specs, T.height, include_missing,
                include_empty)
            names, cols = [], []
            for j, spec in enumerate(specs):
                # غلام (گام ۱۴۶۸): نام ستون بازه زمانی
                # <unit>_<var> است، نه disc_<var>
                names.append(spec.get("bin_name")
                             or spec.get("name"))
                cols.append(bg_column(
                    spec, [c[j] for c in combos]))
            counts = np.array([[float(len(r))]
                               for r in rows_of])
            names += ["GroupCount", "Percent"]
            cols += [counts,
                     100.0 * counts / T.height
                     if T.height else counts]
            return TableArray(names, cols)
        # array form; A itself is the grouping data.  A
        # numeric row vector / cellstr row keeps the old
        # dialect (elements are the observations).
        arg = a[0]
        if isinstance(arg, np.ndarray) and arg.ndim == 2 \
                and arg.shape[0] == 1 and arg.shape[1] > 1 \
                and arg.dtype.kind in "biuf":
            n = arg.shape[1]
            specs = grouping_specs("groupcounts",
                                   arg.reshape(-1, 1), n)
        elif isinstance(arg, CellArray) and arg.shape[0] == 1 \
                and arg.shape[1] > 1 and all(
                    text_of(v) is not None
                    for v in arg.flat_column_major()):
            n = arg.shape[1]
            specs = [spec_text(
                [text_of(v) for v in arg.data[0]], "cellstr")]
        else:
            if isinstance(arg, CellArray):
                items = arg.flat_column_major()
                if not items:
                    err("groupcounts", "A خالی است")
                if all(text_of(v) is not None for v in items):
                    n = len(items)      # cellstr vector
                else:
                    # a cell of vectors: height from the
                    # first vector element
                    n = None
                    for item in items:
                        size = getattr(item, "size", None)
                        if size is not None:
                            n = size
                            break
                    if n is None:
                        err("groupcounts", "A خالی است")
            elif isinstance(arg, (StringArray,
                                  CategoricalArray,
                                  DateTimeArray,
                                  DurationArray)):
                # غلام (گام ۱۴۶۴، X27): صورت آرایه‌ای
                # زمانی groupcounts هم گروه می‌شود
                n = arg.size if min(arg.shape) == 1 \
                    else arg.shape[0]
            else:
                m = numeric("groupcounts", arg, "A")
                if m.ndim != 2 or m.size == 0:
                    err("groupcounts", "A بردار یا ماتریس است")
                n = m.shape[0]
            specs = grouping_specs("groupcounts", arg, n)
        rest, opt_args = split_options(list(a[1:]))
        bins = rest.pop(0) if rest and is_bins(rest[0]) \
            else None
        if rest:
            err("groupcounts",
                "[B,BG,BP] = groupcounts(A[,groupbins]"
                "[,Name,Value])")
        include_missing, include_empty, incl, _ = \
            parse_options("groupcounts", opt_args,
                          bins is not None)
        specs = apply_all_bins("groupcounts", specs, bins,
                               incl, include_empty)
        combos, rows_of = group_rows(specs, n,
                                     include_missing,
                                     include_empty)
        B = np.array([[float(len(r))] for r in rows_of])
        BP = 100.0 * B / n if n else B
        if len(specs) == 1:
            BG = bg_column(specs[0], [c[0] for c in combos])
        else:
            BG = CellArray([[bg_column(
                spec, [c[j] for c in combos])
                for j, spec in enumerate(specs)]])
        return multi_out(it, [B, BG, BP])

    # ---------- grouptransform ----------
    METHODS = ("zscore", "norm", "meancenter", "rescale",
               "meanfill", "linearfill")

    def transform_column(method, v):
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
                    out[:lo] = v[ok][0] + slope * (pos[:lo]
                                                   - lo)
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

    def grouptransform(it, a):
        if len(a) < 3:
            err("grouptransform",
                "B = grouptransform(A, groupvars, "
                "[groupbins,] method)")
        if isinstance(a[0], TableArray):
            err("grouptransform",
                "جدول و timetable پشتیبانی نمی‌شود؛ ستون "
                "عددی بده")
        A = numeric("grouptransform", a[0], "A").astype(float)
        if A.ndim != 2:
            err("grouptransform", "A بردار ستونی یا ماتریس است")
        n = A.shape[0]
        specs = grouping_specs("grouptransform", a[1], n)
        rest = list(a[2:])
        bins = None
        head = rest[0]
        if not is_handle(head) and not (
                text_of(head) is not None and
                text_of(head).strip().lower() in METHODS):
            if is_bins(head):
                bins = rest.pop(0)
            else:
                err("grouptransform",
                    "method یکی از " + " و ".join(METHODS) +
                    " یا دستگیرهٔ تابع است؛ پیش از آن "
                    "groupbins (لبه، شمار بازه یا 'none') "
                    "می‌تواند بیاید")
        if not rest:
            err("grouptransform",
                "method لازم است: grouptransform(A, "
                "groupvars, groupbins, method)")
        method = rest.pop(0)
        if not is_handle(method) and (
                text_of(method) is None or
                text_of(method).strip().lower() not in METHODS):
            err("grouptransform",
                "method یکی از " + " و ".join(METHODS) +
                " یا دستگیرهٔ تابع است")
        _, _, incl, opts = parse_options(
            "grouptransform", rest, bins is not None,
            allowed=("ReplaceValues", "IncludedEdge"))
        replace = True
        if "ReplaceValues" in opts:
            va = numeric("grouptransform",
                         opts["ReplaceValues"],
                         "ReplaceValues")
            if va.size != 1:
                err("grouptransform",
                    "ReplaceValues اسکالر است")
            replace = bool(va.ravel()[0])
        specs = apply_all_bins("grouptransform", specs, bins,
                               incl)
        keys = [tuple(spec["vals"][r] for spec in specs)
                for r in range(n)]
        groups = {}
        for i, k in enumerate(keys):
            groups.setdefault(k, []).append(i)
        B = np.empty_like(A)
        if is_handle(method):
            for idx in groups.values():
                out = it.call_handle(method, [A[idx, :]], 1)
                if type(out) is not np.ndarray or \
                        out.dtype.kind not in "biufc" or \
                        out.ndim != 2 or \
                        out.shape[1] != A.shape[1] or \
                        out.shape[0] not in (1, len(idx)):
                    err("grouptransform",
                        "دستگیره آرایه‌ای با بُعد نخست 1 یا "
                        "برابر اندازهٔ گروه و هم‌عرض A "
                        "برمی‌گرداند")
                B[idx, :] = np.repeat(out, len(idx), axis=0) \
                    if out.shape[0] == 1 else out
        else:
            m = text_of(method).strip().lower()
            for idx in groups.values():
                for c in range(A.shape[1]):
                    B[idx, c] = transform_column(m, A[idx, c])
        result = B if replace else np.hstack([A, B])
        if len(specs) == 1:
            BG = bg_column(specs[0], specs[0]["vals"])
        else:
            BG = CellArray([[bg_column(spec, spec["vals"])
                             for spec in specs]])
        return multi_out(it, [result, BG])

    # ---------- groupfilter ----------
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
        if type(col).__name__ == "StructArray":
            return H["StructArray"](
                col.fields, [col.data[r] for r in rows])
        return col._spawn([col.data[r] for r in rows])

    def filter_rows(it, func, data_cols, specs, height):
        groups = {}
        for r in range(height):
            key = tuple(spec["vals"][r] for spec in specs)
            if any(v is None for v in key):
                continue
            groups.setdefault(key, []).append(r)
        keep = [False] * height
        for rows in groups.values():
            mask = [True] * len(rows)
            for col in data_cols:
                it._nout_stack.append(1)
                try:
                    out = it.call_handle(
                        func, [take_rows(col, rows)], 1)
                finally:
                    it._nout_stack.pop()
                arr = np.asarray(out)
                if arr.dtype != bool or \
                        arr.size not in (1, len(rows)):
                    err("groupfilter",
                        "method برای هر گروه یک مقدار منطقی "
                        "یا بردار منطقی به طول گروه "
                        "برمی‌گرداند")
                vals = [bool(arr.ravel()[0])] * len(rows) \
                    if arr.size == 1 else \
                    [bool(v) for v in arr.ravel(order="F")]
                mask = [m and v for m, v in zip(mask, vals)]
            for r, m in zip(rows, mask):
                keep[r] = m
        return [r for r in range(height) if keep[r]]

    def groupfilter(it, a):
        if len(a) < 3:
            err("groupfilter",
                "G = groupfilter(T, groupvars, [groupbins,] "
                "method)")
        rest = list(a[2:])
        bins = None
        if not is_handle(rest[0]):
            if is_bins(rest[0]):
                bins = rest.pop(0)
            else:
                err("groupfilter",
                    "method دستگیرهٔ تابع است (@(x) "
                    "numel(x) > 2)؛ پیش از آن groupbins "
                    "(لبه، شمار بازه یا 'none') می‌تواند "
                    "بیاید")
        if not rest or not is_handle(rest[0]):
            err("groupfilter",
                "method دستگیرهٔ تابع است (@(x) "
                "numel(x) > 2)")
        func = rest.pop(0)
        # trailing 'IncludedEdge', edge (only with groupbins)
        incl = "left"
        if len(rest) >= 2 and text_of(rest[-2]) is not None \
                and text_of(rest[-2]).strip().lower() == \
                "includededge":
            _, _, incl, _ = parse_options(
                "groupfilter", rest[-2:], bins is not None,
                allowed=("IncludedEdge",))
            rest = rest[:-2]
        if isinstance(a[0], TableArray):
            table = a[0]
            if len(rest) > 1:
                err("groupfilter", "ورودی اضافی داده شد")
            group_idx = resolve_vars(
                "groupfilter", table, a[1], it=it,
                allow_handle=True)
            if not group_idx:
                err("groupfilter",
                    "groupvars دست‌کم یک متغیر دارد")
            group_names = [table.names[i] for i in group_idx]
            if rest:
                data_idx = resolve_vars(
                    "groupfilter", table, rest[0], it=it,
                    allow_handle=True)
                data_names = [table.names[i]
                              for i in data_idx]
            else:
                data_names = [nm for nm in table.names
                              if nm not in group_names]
            if not data_names:
                err("groupfilter",
                    "متغیر داده‌ای برای اعمال method نیست؛ "
                    "datavars بده")
            specs = []
            for i in group_idx:
                spec = column_spec("groupfilter",
                                   table.cols[i],
                                   table.height,
                                   table.names[i])
                if spec is None:
                    err("groupfilter",
                        f"متغیر گروه‌بندی "
                        f"'{table.names[i]}' تک‌ستونی عددی "
                        "یا متنی یا رده‌ای است")
                specs.append(spec)
            specs = apply_all_bins("groupfilter", specs,
                                   bins, incl)
            data_cols = [table.cols[table.names.index(nm)]
                         for nm in data_names]
            rows = filter_rows(it, func, data_cols, specs,
                               table.height)
            # غلام (گام ۱۴۶۴، X28): خروجی سطرهای همان T
            # است؛ از _like می‌گذرد تا Properties (واحد،
            # توضیح، DimensionNames) و نام سطر و زمان
            # timetable بماند، مثل نمایه‌سازی سطری
            return table._like(
                list(table.names),
                [take_rows(c, rows) for c in table.cols],
                rows=rows)
        # array form
        A = a[0]
        if type(A) is not np.ndarray or A.ndim > 2:
            err("groupfilter",
                "ورودی جدول، timetable یا ماتریس عددی است")
        if rest:
            err("groupfilter",
                "در فرم آرایه‌ای datavars نیست")
        A = A.reshape(A.shape[0], -1) if A.ndim == 2 \
            else A.reshape(-1, 1)
        height = A.shape[0]
        specs = grouping_specs("groupfilter", a[1], height)
        specs = apply_all_bins("groupfilter", specs, bins,
                               incl)
        data_cols = [A[:, [j]] for j in range(A.shape[1])]
        rows = filter_rows(it, func, data_cols, specs,
                           height)
        B = A[rows, :] if rows else A[:0, :]
        if len(specs) == 1:
            BG = bg_column(specs[0],
                           [specs[0]["vals"][r]
                            for r in rows])
        else:
            # غلام (گام ۱۴۶۴، X29): BG چندگروهی همیشه
            # سلول‌آرایهٔ بردارهای ستونی است، حتی وقتی
            # همهٔ گروه‌ها عددی‌اند (سند groupfilter)
            BG = CellArray([[bg_column(
                spec, [spec["vals"][r] for r in rows])
                for spec in specs]])
        return multi_out(it, [B, BG])

    return {
        "groupcounts": (
            groupcounts,
            "[B, BG, BP] = groupcounts(A)  یا  "
            "[B, BG, BP] = groupcounts(A, groupbins)  یا  "
            "G = groupcounts(T, groupvars, groupbins)\n"
            "شمار و درصد هر گروه: A بردار یا ماتریس (هر ستون "
            "یک متغیر گروه‌بندی) یا سلولی از بردارها و در "
            "فرم جدولی groupvars نام یا شمارهٔ متغیرهای T "
            "است. groupbins طرح بازه‌بندی است: 'none' یا "
            "بردار لبه‌ها ([edges(i), edges(i+1)) و بازهٔ "
            "واپسین بسته) یا شمار بازه‌های هم‌پهنا یا سلولی "
            "از این‌ها برای هر متغیر؛ گروه بازه‌ای categorical "
            "ترتیبی با برچسب بازه است و در جدول disc_<var> "
            "نام می‌گیرد و ستون‌های GroupCount و Percent "
            "می‌آید. 'IncludedEdge','right' بازه‌ها را "
            "(edges(i), edges(i+1]] می‌کند، "
            "'IncludeMissingGroups' (پیش‌فرض true) NaN و "
            "بیرون‌بازه را گروه گمشده می‌شمارد و "
            "'IncludeEmptyGroups' (پیش‌فرض false) گروه‌های "
            "خالی را نشان می‌دهد. groupbins تابع مستقل نیست؛ "
            "برای بازه‌بندی یک بردار discretize(x, edges, "
            "'categorical') است.\n"
            "مثال: [B, BG, BP] = groupcounts([1;2;3;4], "
            "[0 2.5 5])",
            (-1, 3), CAT),
        "grouptransform": (
            grouptransform,
            "B = grouptransform(A, groupvars, method)  یا  "
            "B = grouptransform(A, groupvars, groupbins, "
            "method)\n"
            "تبدیل گروهی ستون‌های A به ترتیب سطرهای اصلی؛ "
            "روش‌ها 'zscore' و 'norm' و 'meancenter' و "
            "'rescale' و 'meanfill' و 'linearfill' یا "
            "دستگیرهٔ تابع (خروجی با بُعد نخست 1 تکرار "
            "می‌شود). groupbins طرح بازه‌بندی متغیر "
            "گروه‌بندی است: 'none' یا بردار لبه‌ها یا شمار "
            "بازه‌ها یا سلولی از این‌ها، با "
            "'IncludedEdge','right' برای بازه‌های "
            "(edges(i), edges(i+1]]؛ NaN و بیرون‌بازه یک "
            "گروه‌اند. 'ReplaceValues', false ستون‌های "
            "تبدیل‌شده را به A می‌افزاید و [B, BG] مقادیر "
            "گروه‌بندی هر سطر را نیز می‌دهد (با groupbins "
            "برچسب بازهٔ categorical)؛ جدول پشتیبانی "
            "نمی‌شود.\n"
            "مثال: B = grouptransform([10;20;30;40], "
            "[1;2;3;4], [0 2.5 5], 'meancenter')",
            (-1, 2), CAT),
        "groupfilter": (
            groupfilter,
            "G = groupfilter(T, groupvars, method[, "
            "datavars])  یا  G = groupfilter(T, groupvars, "
            "groupbins, method)  یا  [B, BG] = "
            "groupfilter(A, groupvars, groupbins, method)\n"
            "method (دستگیرهٔ تابع) را روی هر متغیر داده "
            "(پیش‌فرض: همهٔ متغیرهای غیرگروه‌بندی) در هر "
            "گروه صدا می‌زند؛ مقدار منطقی اسکالر همهٔ گروه "
            "را نگه می‌دارد یا می‌اندازد و بردار منطقی "
            "سطرهای درست را نگه می‌دارد و همهٔ متغیرها باید "
            "درست باشند. groupbins طرح بازه‌بندی متغیر "
            "گروه‌بندی است: 'none' یا بردار لبه‌ها یا شمار "
            "بازه‌ها یا سلولی از این‌ها، با "
            "'IncludedEdge','right'؛ سطر NaN و بیرون‌بازه "
            "گروهی ندارد و می‌افتد و BG برچسب بازهٔ "
            "سطرهای مانده است.\n"
            "مثال: [B, BG] = groupfilter([10;20;30;40], "
            "[1;2;3;4], [0 2.5 5], @(x) mean(x) > 15)",
            (-1, 2), CAT),
    }
