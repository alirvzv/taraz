"""Plan-2 step 189 (Lane 1): discretize / groupsummary with the
MathWorks contract (discretize and groupsummary pages, R2023b),
replacing the phase-194 versions.  The old discretize lacked
the values form; the old groupsummary took a non-MATLAB
signature groupsummary(groups, values[, method]), so the
documented groupsummary(A, groupvars, 'mean') silently
summarised the grouping argument, and the table form, the
'mode'/'nummissing'/'numunique'/'nnz'/'all' methods, function
handles, groupbins and the Include* options were all absent.

Implemented:
- discretize(X, edges | N [, values | 'categorical'[, names]]
  [, 'IncludedEdge', 'left'|'right']), [Y, E] returns edges.
  Bins are [e_i, e_{i+1}) (last bin closed) or, with
  'right', (e_i, e_{i+1}] (first bin closed); outside and
  NaN give NaN (numeric values) or <undefined> (categorical).
  values is a numeric or categorical vector with one element
  per bin.
- groupsummary(A, groupvars, [groupbins,] method
  [, name, value]) array form and groupsummary(T, groupvars,
  [groupbins,] [method [, datavars]] [, name, value]) table
  form (datavars exists only for tables in the documented
  syntax).  Methods 'sum','mean','median','mode','var','std'
  (sample, N-1),'min','max','range','nummissing','numunique',
  'nnz','all', a cell/string array of methods, and function
  handles (output first dimension 1; multi-input handles take
  a cell array A, or datavars as a cell array for tables).
  Named methods omit NaN except 'nummissing'; handles see the
  raw group data.  groupbins is an edges vector, a number of
  bins, 'none', or a cell array of those per grouping
  variable.  [B, BG, BC] returns group combinations and
  counts for array input.  'IncludeMissingGroups' (default
  true), 'IncludeEmptyGroups' (default false) and
  'IncludedEdge' (only with groupbins) follow the page.

Rejected by name, never approximated: complex data,
pattern/vartype/function-handle variable selectors, and
datetime/duration as array-form data A.  Datetime/duration
grouping variables without binning group by their serial
value (step 1465, the adjacent gap left by step 1464 X27).
Step 1468 closes the remaining time-bin gap: time-unit
groupbins ('second'..'century' and the component units
'secondofminute'..'quarterofyear'), datetime/duration bin
edges, duration/calendarDuration bin widths and a bin count
on a time grouping variable, in array and table form and
on a timetable's row times (output is a table, bin variable
named <unit>_<var> or disc_<var>); 'IncludedEdge','right'
applies to interval bins, 'IncludeMissingGroups' defaults
true and 'IncludeEmptyGroups' fills the bins between the
first and last (full component domain for component units).
Table datavars may be datetime/duration for the methods
that are defined on them.
Table datavars default to the nongrouping numeric/logical
variables; a specified non-numeric datavar is an error.

Witness: test_compat189.py -- 20 of 26 guard tests red
before (5 failures + 15 errors; the 6 passing were the
already-working discretize basics and error assertions),
26 green after; reference values hand-computed.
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
    # غلام (گام ۱۴۶۵): نوع‌های زمانی برای گروه‌بندی
    # datetime/duration بی‌بازه‌بندی در groupsummary لازم‌اند
    DateTimeArray = H["DateTimeArray"]
    DurationArray = H["DurationArray"]
    # غلام (گام ۱۴۶۸): تبدیل سریال↔datetime و نوع
    # calendarDuration از هسته خوانده می‌شود، مثل ۲۴۱
    import mr as _mr
    CAT = "آمار و احتمال"
    METHODS = ("sum", "mean", "median", "mode", "var", "std",
               "min", "max", "range", "nummissing",
               "numunique", "nnz")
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

    def handle_arity(v):
        params = getattr(v, "params", None)
        return len(params) if params is not None else None

    def numeric(name, arg, what):
        if type(arg).__name__ in ("TableArray",):
            err(name, "جدول این‌جا نمی‌آید")
        if text_of(arg) is not None or is_handle(arg) or \
                isinstance(arg, (CellArray, StringArray,
                                  CategoricalArray)):
            err(name, f"{what} آرایهٔ عددی است")
        try:
            a = np.asarray(as_array(arg))
        except EvalError:
            raise
        except Exception:
            err(name, f"{what} آرایهٔ عددی است")
        if a.dtype.kind not in "biuf":
            err(name, f"{what} آرایهٔ عددی حقیقی است؛ مختلط و "
                      "datetime/duration پشتیبانی نمی‌شود")
        return a

    # ---------------- discretize ----------------
    def bin_index(x, edges, incl):
        """float array of bin numbers, NaN outside (phase-194
        semantics, which matched the page)."""
        bins = np.full(x.shape, np.nan)
        flat_x, flat_b = x.ravel(), bins.ravel()
        for k, v in enumerate(flat_x):
            if np.isnan(v):
                continue
            if incl == "left":
                if edges[0] <= v < edges[-1]:
                    flat_b[k] = np.searchsorted(edges, v,
                                                side="right")
                elif v == edges[-1]:
                    flat_b[k] = len(edges) - 1
            else:
                if edges[0] < v <= edges[-1]:
                    flat_b[k] = np.searchsorted(edges, v,
                                                side="left")
                elif v == edges[0]:
                    flat_b[k] = 1
        return bins

    def edge_label(v):
        if np.isinf(v):
            return "Inf" if v > 0 else "-Inf"
        return f"{float(v):.15g}"

    def bin_labels(edges, incl):
        nb = len(edges) - 1
        labels = []
        for j in range(nb):
            lo, hi = edge_label(edges[j]), edge_label(edges[j + 1])
            if incl == "left":
                labels.append(f"[{lo}, {hi}]" if j == nb - 1
                              else f"[{lo}, {hi})")
            else:
                labels.append(f"[{lo}, {hi}]" if j == 0
                              else f"({lo}, {hi}]")
        return labels

    def discretize(it, a):
        if len(a) < 2:
            err("discretize", "discretize(X, edges) یا "
                              "discretize(X, N)")
        x = numeric("discretize", a[0], "X").astype(float)
        rest = list(a[2:])
        incl = "left"
        values = None          # numeric vector or categorical
        categorical = False
        catnames = None
        i = 0
        while i < len(rest):
            t = text_of(rest[i])
            key = t.strip().lower() if t is not None else None
            if key == "includededge":
                if i + 1 >= len(rest):
                    err("discretize", "IncludedEdge مقدار "
                                      "می‌خواهد: 'left' یا 'right'")
                v = text_of(rest[i + 1])
                if v is None or v.strip().lower() not in (
                        "left", "right"):
                    err("discretize", "IncludedEdge یکی از "
                                      "'left' و 'right' است")
                incl = v.strip().lower()
                i += 2
            elif key == "categorical":
                if categorical or values is not None:
                    err("discretize", "'categorical' و values "
                                      "با هم نمی‌آیند")
                categorical = True
                i += 1
                if i < len(rest):
                    nxt = text_of(rest[i])
                    if nxt is None or \
                            nxt.strip().lower() != "includededge":
                        catnames = rest[i]
                        i += 1
            elif values is None and not categorical and i == 0:
                values = rest[i]
                i += 1
            else:
                err("discretize",
                    "گزینهٔ ناشناخته؛ صورت‌ها discretize(X, "
                    "edges[, values])، discretize(X, N)، "
                    "discretize(X, edges, 'categorical'[, "
                    "catnames]) و 'IncludedEdge', 'left'/'right' "
                    "است")
        second = numeric("discretize", a[1],
                         "لبه‌ها یا شمار بازه‌ها").astype(float)
        if second.size == 1:
            nb = float(second.ravel()[0])
            if not np.isfinite(nb) or nb < 1 or nb != int(nb):
                err("discretize", "شمار بازه‌ها عدد صحیح مثبت است")
            finite = x[np.isfinite(x)]
            if finite.size == 0:
                err("discretize", "X هیچ مقدار متناهی ندارد")
            lo, hi = finite.min(), finite.max()
            if lo == hi:
                edges = np.linspace(lo - 0.5, hi + 0.5,
                                    int(nb) + 1)
            else:
                edges = np.linspace(lo, hi, int(nb) + 1)
        else:
            edges = second.ravel()
            if edges.size < 2:
                err("discretize", "دست‌کم دو لبه لازم است")
            if np.isnan(edges).any():
                err("discretize", "لبهٔ NaN نمی‌شود")
            with np.errstate(invalid="ignore"):
                if not bool(np.all(np.diff(edges) > 0)):
                    err("discretize", "لبه‌ها باید صعودیِ اکید "
                                      "باشند")
        bins = bin_index(x, edges, incl)
        nb = len(edges) - 1
        if categorical:
            if catnames is None:
                cats = bin_labels(edges, incl)
            else:
                if isinstance(catnames,
                              (CellArray, StringArray)):
                    cats = [text_of(v) for v in
                            catnames.flat_column_major()]
                elif isinstance(catnames, str):
                    cats = [catnames]
                else:
                    cats = [None]
                cats = [c.strip() if isinstance(c, str) else c
                        for c in cats]
                if len(cats) != nb or any(
                        not isinstance(c, str) or not c
                        for c in cats):
                    err("discretize",
                        f"catnames باید {nb} نام ردهٔ غیرخالی "
                        "باشد، یکی برای هر بازه")
            if len(set(cats)) != len(cats):
                err("discretize", "نام رده‌ها باید یکتا باشند")
            rows = [[None if np.isnan(bins[r, c])
                     else cats[int(bins[r, c]) - 1]
                     for c in range(bins.shape[1])]
                    for r in range(bins.shape[0])]
            return multi_out(it, [
                CategoricalArray(rows, cats, True),
                edges.reshape(1, -1)])
        if values is not None:
            if isinstance(values, CategoricalArray):
                vals = values.flat_column_major()
                if len(vals) != nb:
                    err("discretize",
                        f"values باید {nb} عنصر داشته باشد، "
                        "یکی برای هر بازه")
                rows = [[None if np.isnan(bins[r, c])
                         else vals[int(bins[r, c]) - 1]
                         for c in range(bins.shape[1])]
                        for r in range(bins.shape[0])]
                return multi_out(it, [
                    CategoricalArray(rows, list(values.cats),
                                     values.ordinal),
                    edges.reshape(1, -1)])
            vals = numeric("discretize", values,
                           "values").astype(float).ravel()
            if vals.size != nb:
                err("discretize",
                    f"values باید {nb} عنصر داشته باشد، یکی "
                    "برای هر بازه")
            out = np.full(x.shape, np.nan)
            ok = ~np.isnan(bins)
            out[ok] = vals[bins[ok].astype(int) - 1]
            return multi_out(it, [out, edges.reshape(1, -1)])
        return multi_out(it, [bins, edges.reshape(1, -1)])

    # ---------------- groupsummary ----------------
    def stat(name, col):
        """Named-method statistic; NaN omitted except
        nummissing (col may be empty for an empty group)."""
        col = np.asarray(col, dtype=float)
        if name == "nummissing":
            return float(np.isnan(col).sum())
        v = col[~np.isnan(col)]
        if name == "numunique":
            return float(len(set(v.tolist())))
        if name == "nnz":
            return float(np.count_nonzero(v))
        if name == "sum":
            return float(v.sum())          # 0 when all missing
        if v.size == 0:
            return np.nan
        if name == "mean":
            return float(v.mean())
        if name == "median":
            return float(np.median(v))
        if name == "mode":
            uniq, counts = np.unique(v, return_counts=True)
            return float(uniq[np.argmax(counts)])
        if name == "var":
            return float(v.var(ddof=1)) if v.size > 1 else 0.0
        if name == "std":
            return float(v.std(ddof=1)) if v.size > 1 else 0.0
        if name == "min":
            return float(v.min())
        if name == "max":
            return float(v.max())
        return float(v.max() - v.min())    # range

    # A grouping variable spec: dict(kind, vals, domain, cats,
    # ordinal, name).  vals holds one key per row (float / str
    # / bool) or None for missing; domain is the full possible
    # value list in sorted order (for empty groups).
    def spec_numeric(vals, logical=False, name=None):
        vals = [None if (isinstance(v, float) and np.isnan(v))
                else v for v in vals]
        if logical:
            domain = [False, True]
        else:
            domain = sorted({v for v in vals if v is not None})
        return {"kind": "logical" if logical else "numeric",
                "vals": vals, "domain": domain, "name": name}

    def spec_text(vals, kind="string", name=None):
        domain = sorted({v for v in vals if v is not None})
        return {"kind": kind, "vals": list(vals),
                "domain": domain, "name": name}

    def spec_categorical(vals, cats, ordinal, name=None):
        return {"kind": "categorical", "vals": list(vals),
                "domain": list(cats), "cats": list(cats),
                "ordinal": ordinal, "name": name}

    # غلام (گام ۱۴۶۵): متغیر گروه‌بندی datetime/duration با
    # کلید سریالی (روز، NaN یعنی NaT/گمشده) گروه می‌شود و
    # قالب نگه داشته می‌شود تا BG/ستون جدول همان نوع بماند؛
    # پیش از این column_values آن را به numeric می‌فرستاد و
    # «datetime عدد نیست» می‌گرفت (شکاف مجاور گام ۱۴۶۴)
    def spec_time(vals, kind, template, name=None):
        # غلام (گام ۱۴۶۸): None (NaT پس از بازه‌بندی) هم
        # گمشده است، نه فقط NaN سریالی
        vals = [None if v is None or
                (isinstance(v, float) and np.isnan(v))
                else float(v) for v in vals]
        return {"kind": kind, "vals": vals,
                "domain": sorted({v for v in vals
                                   if v is not None}),
                "name": name, "template": template}

    def column_values(name, arg, n, what="groupvars"):
        """One grouping vector -> list of n raw values, or
        None if arg is not a single vector of length n."""
        if isinstance(arg, CategoricalArray):
            if arg.shape == (n, 1) or arg.size == n:
                return ("categorical", arg.flat_column_major(),
                        list(arg.cats), arg.ordinal)
            return None
        if isinstance(arg, StringArray):
            if arg.size == n:
                return ("string", arg.flat_column_major(),
                        None, False)
            return None
        if isinstance(arg, CellArray):
            items = arg.flat_column_major()
            if len(items) == n and all(
                    text_of(v) is not None for v in items):
                return ("cellstr",
                        [text_of(v) for v in items], None, False)
            return None
        if text_of(arg) is not None or is_handle(arg):
            return None
        # غلام (گام ۱۴۶۵): بردار زمانی تک‌ستونی/تک‌سطری؛
        # قالب در جای cats tuple برمی‌گردد تا make_spec
        # همان نوع را برای خروجی نگه دارد
        if isinstance(arg, (DateTimeArray, DurationArray)):
            if arg.size == n and min(arg.shape) == 1:
                return ("datetime"
                        if isinstance(arg, DateTimeArray)
                        else "duration",
                        arg.flat_column_major(), arg, False)
            return None
        if isinstance(arg, np.ndarray) and \
                arg.dtype.kind == "b" and arg.size == n and \
                min(arg.shape) == 1:
            return ("logical", [bool(v) for v in arg.ravel()],
                    None, False)
        a = numeric(name, arg, what)
        if a.size == n and min(a.shape) == 1:
            if a.dtype.kind == "b":
                return ("logical",
                        [bool(v) for v in a.ravel()], None, False)
            return ("numeric",
                    [float(v) for v in a.ravel()], None, False)
        return None

    def make_spec(parsed, name=None):
        kind, vals, cats, ordinal = parsed
        if kind in ("datetime", "duration"):
            return spec_time(vals, kind, cats, name)
        if kind == "categorical":
            return spec_categorical(vals, cats, ordinal, name)
        if kind in ("string", "cellstr"):
            return spec_text(vals, kind, name)
        return spec_numeric(vals, kind == "logical", name)

    def grouping_specs(arg, n):
        """Array-form groupvars -> list of specs."""
        one = column_values("groupsummary", arg, n)
        if one is not None:
            return [make_spec(one)]
        specs = []
        if isinstance(arg, CellArray):
            for item in arg.flat_column_major():
                parsed = column_values("groupsummary", item, n)
                if parsed is not None:
                    specs.append(make_spec(parsed))
                    continue
                a = numeric("groupsummary", item, "groupvars")
                if a.ndim == 2 and a.shape[0] == n:
                    for c in range(a.shape[1]):
                        specs.append(make_spec(column_values(
                            "groupsummary", a[:, [c]], n)))
                    continue
                err("groupsummary",
                    "هر متغیر گروه‌بندی بردار ستونی به طول "
                    "سطرهای A است")
            if not specs:
                err("groupsummary", "groupvars خالی است")
            return specs
        if isinstance(arg, (StringArray, CategoricalArray)):
            if arg.shape[0] != n:
                err("groupsummary",
                    "groupvars به شمار سطرهای A سطر دارد")
            for c in range(arg.shape[1]):
                col = [arg.data[r][c] for r in range(n)]
                if isinstance(arg, CategoricalArray):
                    specs.append(spec_categorical(
                        col, list(arg.cats), arg.ordinal))
                else:
                    specs.append(spec_text(col, "string"))
            return specs
        # غلام (گام ۱۴۶۵): ماتریس زمانی چندستونی مثل ماتریس
        # عددی است؛ هر ستون یک متغیر گروه‌بندی جدا
        if isinstance(arg, (DateTimeArray, DurationArray)):
            if arg.shape[0] != n:
                err("groupsummary",
                    "groupvars به شمار سطرهای A سطر دارد")
            kind = "datetime" if isinstance(
                arg, DateTimeArray) else "duration"
            for c in range(arg.shape[1]):
                col = [arg.data[r][c] for r in range(n)]
                specs.append(spec_time(
                    col, kind,
                    arg._spawn([[v] for v in col])))
            return specs
        a = numeric("groupsummary", arg, "groupvars")
        if a.ndim == 2 and a.shape[0] == n:
            for c in range(a.shape[1]):
                specs.append(make_spec(column_values(
                    "groupsummary", a[:, [c]], n)))
            return specs
        err("groupsummary",
            "groupvars بردار ستونی یا ماتریس یا سلولی از "
            "بردارها به طول سطرهای A است")

    # غلام (گام ۱۴۶۸): بازه‌بندی زمانی groupsummary؛ منطق
    # کلید بازه همان گام ۲۴۱/۱۴۶۴ است (آغاز بازه، هفته از
    # یکشنبه، مؤلفه‌ای‌ها مقدار مؤلفه) تا دو پیاده‌سازی
    # واگرا نشوند؛ واحدهای duration طبق سند فقط
    # second/minute/hour/day/year‌اند
    _FIXED_DAYS = {"second": 1.0 / 86400, "minute": 1.0 / 1440,
                   "hour": 1.0 / 24, "day": 1.0, "week": 7.0}
    _DAY_NAMES = ("Sunday", "Monday", "Tuesday", "Wednesday",
                  "Thursday", "Friday", "Saturday")
    _MONTH_NAMES = ("January", "February", "March", "April",
                    "May", "June", "July", "August",
                    "September", "October", "November",
                    "December")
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

    def time_bin_key(x, unit, is_dt):
        """Bin-start serial for interval units, component
        value for component units; x is a serial day count
        and never None here."""
        if unit in _FIXED_DAYS and unit != "week":
            scale = 1.0 / _FIXED_DAYS[unit]
            return math.floor(x * scale + 1e-9) / scale
        if unit == "week":
            if not is_dt:
                err("groupsummary",
                    "دسته‌بندی duration با 'week' در سند "
                    "نیست؛ 'second' تا 'day' و 'year' هست")
            when = _mr._from_datenum(math.floor(x))
            return math.floor(x) - (when.weekday() + 1) % 7
        if unit == "year" and not is_dt:
            width = 365.2425        # years(1) in days
            return math.floor(x / width + 1e-9) * width
        if not is_dt:
            err("groupsummary",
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
        err("groupsummary",
            f"groupbins زمانی '{unit}' شناخته نیست")

    def next_bin_start(start, unit, is_dt):
        """Start of the interval bin after the one starting
        at serial `start` (interval units only)."""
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

    def interval_domain(vals, unit, is_dt, include_empty):
        """Domain of an interval-binned spec: the bins
        present, or every bin from first to last when empty
        groups are included (so a gap month appears)."""
        present = sorted({v for v in vals if v is not None})
        if not include_empty or len(present) < 2:
            return present
        domain = [present[0]]
        while domain[-1] < present[-1] - 1e-9:
            if len(domain) > 200000:
                err("groupsummary",
                    "IncludeEmptyGroups با این واحد وقت "
                    "بیش از 200000 بازه می‌سازد؛ واحد "
                    "بزرگ‌تری بده")
            domain.append(next_bin_start(domain[-1], unit,
                                         is_dt))
        return domain

    def apply_bins(spec, bins, incl, n, include_empty=False):
        """Bin one grouping spec.  The result carries
        bin_name for the table form: <unit>_<var> for a
        time unit, disc_<var> for edges/width/count."""
        name = spec.get("name")
        t = text_of(bins)
        if t is not None:
            key = t.strip().lower()
            if key == "none":
                return spec
            if key not in TIME_UNITS:
                err("groupsummary",
                    "groupbins یکی از 'none'، واحد وقت، "
                    "بردار لبه‌ها، شمار بازه‌ها یا پهنای "
                    "زمانی است")
            if spec["kind"] not in ("datetime", "duration"):
                err("groupsummary",
                    "groupbins زمانی (واحد وقت) فقط بر "
                    "متغیر گروه‌بندی datetime/duration "
                    "می‌نشیند")
            is_dt = spec["kind"] == "datetime"
            vals = [None if v is None else
                    time_bin_key(v, key, is_dt)
                    for v in spec["vals"]]
            # غلام (گام ۱۴۶۸): IncludedEdge='right' بازهٔ
            # (آغاز، پایان] است و برچسبش لبهٔ راست؛ مقدار
            # روی مرز به بازهٔ پیشین می‌رود
            if incl == "right" and key not in \
                    _COMPONENT_DOMAIN and key not in (
                        "dayname", "monthname"):
                vals = [None if v is None else
                        v if abs(spec["vals"][i] - v) < 1e-9
                        else next_bin_start(v, key, is_dt)
                        for i, v in enumerate(vals)]
            if key in ("dayname", "monthname"):
                cats = list(_DAY_NAMES if key == "dayname"
                            else _MONTH_NAMES)
                out = spec_categorical(vals, cats, False, name)
            elif key in _COMPONENT_DOMAIN:
                out = spec_numeric(
                    [None if v is None else float(v)
                     for v in vals], False, name)
                out["domain"] = [float(v) for v in
                                 _COMPONENT_DOMAIN[key]]
            else:
                out = spec_time(vals, spec["kind"],
                                spec["template"], name)
                out["domain"] = interval_domain(
                    vals, key, is_dt, include_empty)
            if name:
                out["bin_name"] = f"{key}_{name}"
            return out
        # غلام (گام ۱۴۶۸): لبه‌های datetime/duration و
        # پهنای duration/calendarDuration بر متغیر زمانی
        if isinstance(bins, _mr.CalendarDurationArray):
            if spec["kind"] != "datetime" or bins.size != 1:
                err("groupsummary",
                    "پهنای calendarDuration اسکالر فقط بر "
                    "متغیر datetime می‌نشیند")
            months, days, secs = bins.data[0][0]
            if months and not days and not secs:
                if months < 0:
                    err("groupsummary",
                        "پهنای groupbins مثبت است")
                vals = []
                for v in spec["vals"]:
                    if v is None:
                        vals.append(None)
                        continue
                    when = _mr._from_datenum(v)
                    total = when.year * 12 + when.month - 1
                    total -= total % months
                    year, month = divmod(total, 12)
                    import datetime as _dtmod
                    start = _mr._datenum_of(_dtmod.datetime(
                        year, month + 1, 1))
                    if incl == "right" and abs(v - start) > 1e-9:
                        total += months
                        year, month = divmod(total, 12)
                        start = _mr._datenum_of(
                            _dtmod.datetime(year, month + 1, 1))
                    vals.append(start)
                out = spec_time(vals, "datetime",
                                spec["template"], name)
                # domain steps by the calendar width
                present = sorted({v for v in vals
                                  if v is not None})
                if include_empty and len(present) > 1:
                    domain = [present[0]]
                    while domain[-1] < present[-1] - 1e-9:
                        when = _mr._from_datenum(domain[-1])
                        total = (when.year * 12 + when.month
                                 - 1 + months)
                        year, month = divmod(total, 12)
                        import datetime as _dtmod
                        domain.append(_mr._datenum_of(
                            _dtmod.datetime(year, month + 1,
                                            1)))
                    out["domain"] = domain
            elif not months and (days or secs):
                width = days + secs / 86400.0
                out = width_spec(spec, width, incl,
                                 include_empty)
            else:
                err("groupsummary",
                    "پهنای calendarDuration آمیخته پشتیبانی "
                    "نمی‌شود؛ ماه خالص یا روز/ثانیهٔ خالص بده")
            if name:
                out["bin_name"] = f"disc_{name}"
            return out
        if isinstance(bins, (DateTimeArray, DurationArray)):
            if spec["kind"] not in ("datetime", "duration"):
                err("groupsummary",
                    "groupbins زمانی فقط بر متغیر "
                    "گروه‌بندی datetime/duration می‌نشیند")
            if (isinstance(bins, DateTimeArray)
                    != (spec["kind"] == "datetime")):
                err("groupsummary",
                    "لبه‌ها و متغیر گروه‌بندی هم‌نوع‌اند: "
                    "datetime با datetime و duration با "
                    "duration")
            edges = [float(row[0]) for row in bins.data]
            if isinstance(bins, DurationArray) \
                    and len(edges) == 1:
                if not edges[0] > 0:
                    err("groupsummary",
                        "پهنای groupbins مثبت است")
                out = width_spec(spec, edges[0], incl,
                                 include_empty)
                if name:
                    out["bin_name"] = f"disc_{name}"
                return out
            if len(edges) < 2 or any(
                    math.isnan(e) for e in edges) or any(
                    edges[k + 1] <= edges[k]
                    for k in range(len(edges) - 1)):
                err("groupsummary",
                    "لبه‌های groupbins صعودیِ اکید و دست‌کم "
                    "دو تایند")
            labels = time_bin_labels(edges, incl,
                                     spec["kind"])
            vals = edge_vals(spec["vals"], edges, labels,
                             incl)
            out = spec_categorical(vals, labels, True, name)
            if name:
                out["bin_name"] = f"disc_{name}"
            return out
        if spec["kind"] in ("datetime", "duration"):
            # شمار بازه بر متغیر زمانی: لبه‌های هم‌فاصله
            # میان کمینه و بیشینهٔ سریالی
            a = numeric("groupsummary", bins, "groupbins") \
                .astype(float)
            if a.size != 1:
                err("groupsummary",
                    "groupbins متغیر زمانی واحد وقت، "
                    "پهنای duration یا لبه‌های "
                    "datetime/duration یا شمار بازه‌هاست؛ "
                    "لبهٔ عددی خام بر زمان معنا ندارد")
            nb = float(a.ravel()[0])
            if not np.isfinite(nb) or nb < 1 or nb != int(nb):
                err("groupsummary",
                    "شمار بازه‌های groupbins عدد صحیح "
                    "مثبت است")
            present = [v for v in spec["vals"]
                       if v is not None]
            if not present:
                err("groupsummary",
                    "متغیر گروه‌بندی مقدار متناهی ندارد")
            lo, hi = min(present), max(present)
            edges = list(np.linspace(lo - 0.5, hi + 0.5,
                                     int(nb) + 1)) \
                if lo == hi else list(
                    np.linspace(lo, hi, int(nb) + 1))
            labels = time_bin_labels(edges, incl,
                                     spec["kind"])
            vals = edge_vals(spec["vals"], edges, labels,
                             incl)
            out = spec_categorical(vals, labels, True, name)
            if name:
                out["bin_name"] = f"disc_{name}"
            return out
        if spec["kind"] not in ("numeric", "logical"):
            err("groupsummary",
                "groupbins عددی فقط بر متغیر گروه‌بندی "
                "عددی می‌نشیند")
        a = numeric("groupsummary", bins, "groupbins") \
            .astype(float)
        x = np.array([np.nan if v is None else float(v)
                      for v in spec["vals"]])
        if a.size == 1:
            nb = float(a.ravel()[0])
            if not np.isfinite(nb) or nb < 1 or nb != int(nb):
                err("groupsummary",
                    "شمار بازه‌های groupbins عدد صحیح مثبت است")
            finite = x[np.isfinite(x)]
            if finite.size == 0:
                err("groupsummary",
                    "متغیر گروه‌بندی مقدار متناهی ندارد")
            lo, hi = finite.min(), finite.max()
            edges = np.linspace(lo - 0.5, hi + 0.5, int(nb) + 1) \
                if lo == hi else np.linspace(lo, hi, int(nb) + 1)
        else:
            edges = a.ravel()
            if edges.size < 2 or np.isnan(edges).any() or \
                    not bool(np.all(np.diff(edges) > 0)):
                err("groupsummary",
                    "لبه‌های groupbins صعودیِ اکید و دست‌کم دو "
                    "تایند")
        labels = bin_labels(edges, incl)
        idx = bin_index(x.reshape(-1, 1), edges, incl).ravel()
        vals = [None if np.isnan(v) else labels[int(v) - 1]
                for v in idx]
        out = spec_categorical(vals, labels, True, name)
        if name:
            out["bin_name"] = f"disc_{name}"
        return out

    def width_spec(spec, width, incl, include_empty):
        """Fixed-width time bins anchored at serial 0, the
        same anchor steps 241/361 use."""
        vals = []
        for v in spec["vals"]:
            if v is None:
                vals.append(None)
                continue
            start = math.floor(v / width + 1e-9) * width
            if incl == "right" and abs(v - start) > 1e-9:
                start += width
            vals.append(start)
        out = spec_time(vals, spec["kind"], spec["template"],
                        spec.get("name"))
        present = sorted({v for v in vals if v is not None})
        if include_empty and len(present) > 1:
            domain = [present[0]]
            while domain[-1] < present[-1] - 1e-9:
                if len(domain) > 200000:
                    err("groupsummary",
                        "IncludeEmptyGroups با این پهنا "
                        "بیش از 200000 بازه می‌سازد")
                domain.append(domain[-1] + width)
            out["domain"] = domain
        return out

    def edge_vals(vals, edges, labels, incl):
        out = []
        for v in vals:
            idx = None
            if v is not None:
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
            out.append(None if idx is None else labels[idx])
        return out

    def time_bin_labels(edges, incl, kind):
        def lab(v):
            if kind == "datetime":
                when = _mr._from_datenum(v)
                if (when.hour, when.minute, when.second,
                        when.microsecond) == (0, 0, 0, 0):
                    return when.strftime("%d-%b-%Y")
                return when.strftime("%d-%b-%Y %H:%M:%S")
            return f"{v * 24:.15g} hr"
        labels = []
        for j in range(len(edges) - 1):
            lo, hi = lab(edges[j]), lab(edges[j + 1])
            if incl == "left":
                labels.append(
                    f"[{lo}, {hi}]" if j == len(edges) - 2
                    else f"[{lo}, {hi})")
            else:
                labels.append(f"[{lo}, {hi}]" if j == 0
                              else f"({lo}, {hi}]")
        return labels

    def parse_methods(arg):
        """-> list of ('name', str) / ('handle', fn) or None
        if arg cannot be a method specification."""
        if is_handle(arg):
            return [("handle", arg)]
        t = text_of(arg)
        if t is not None:
            key = t.strip().lower()
            if key == "all":
                return [("name", m) for m in METHODS]
            if key in METHODS:
                return [("name", key)]
            return None
        if isinstance(arg, (CellArray, StringArray)):
            items = arg.flat_column_major()
            if not items:
                return None
            out = []
            for item in items:
                sub = parse_methods(item)
                if sub is None:
                    return None
                out.extend(sub)
            return out
        return None

    def is_bins(arg):
        if text_of(arg) is not None:
            return text_of(arg).strip().lower() in \
                ("none",) + TIME_UNITS
        if is_handle(arg):
            return False
        if isinstance(arg, CellArray):
            items = arg.flat_column_major()
            return bool(items) and all(is_bins(v) for v in items)
        if isinstance(arg, (StringArray, CategoricalArray)):
            return False
        # غلام (گام ۱۴۶۸): لبه/پهنای زمانی هم groupbins است
        if isinstance(arg, (DateTimeArray, DurationArray,
                            _mr.CalendarDurationArray)):
            return arg.size >= 1
        try:
            a = np.asarray(as_array(arg))
        except Exception:
            return False
        return a.dtype.kind in "biuf" and a.size >= 1

    def parse_options(rest, have_bins):
        opts = H["name_value"]("groupsummary", rest, OPTIONS)
        include_missing = True
        include_empty = False
        incl = "left"
        for key in ("IncludeMissingGroups",
                    "IncludeEmptyGroups"):
            if key in opts:
                v = opts[key]
                a = numeric("groupsummary", v, key)
                if a.size != 1:
                    err("groupsummary", f"{key} اسکالر منطقی است")
                if key == "IncludeMissingGroups":
                    include_missing = bool(a.ravel()[0])
                else:
                    include_empty = bool(a.ravel()[0])
        if "IncludedEdge" in opts:
            if not have_bins:
                err("groupsummary",
                    "IncludedEdge فقط با groupbins می‌آید")
            v = opts["IncludedEdge"]
            if not isinstance(v, str) or \
                    v.strip().lower() not in ("left", "right"):
                err("groupsummary",
                    "IncludedEdge یکی از 'left' و 'right' است")
            incl = v.strip().lower()
        return include_missing, include_empty, incl

    def split_options(rest):
        """Split trailing name-value pairs from positional
        args: the first text arg naming an option starts
        them."""
        for i, arg in enumerate(rest):
            t = text_of(arg)
            if t is not None and t.strip().lower() in \
                    tuple(o.lower() for o in OPTIONS):
                return rest[:i], rest[i:]
        return rest, []

    def group_rows(specs, n, include_missing, include_empty):
        """-> (combos, rows_of): combos sorted by domain
        order (missing last), rows_of[i] row indices."""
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
                key=lambda k: tuple(rank[j][k[j]]
                                     for j in range(len(specs))))
        rows_of = [[r for r in range(n) if keys[r] == combo]
                   for combo in combos]
        return combos, rows_of

    def bg_column(spec, combos, col):
        vals = [combo[col] for combo in combos]
        kind = spec["kind"]
        if kind == "numeric":
            return np.array([[np.nan if v is None else v]
                             for v in vals], dtype=float)
        if kind == "logical":
            return np.array([[bool(v)] for v in vals], dtype=bool)
        if kind == "string":
            return StringArray([[v] for v in vals])
        if kind == "cellstr":
            return CellArray([[v] for v in vals])
        # غلام (گام ۱۴۶۵): BG/ستون گروه زمانی از قالب ساخته
        # می‌شود تا datetime/duration بماند، نه عدد سریالی
        if kind in ("datetime", "duration"):
            return spec["template"]._spawn(
                [[np.nan if v is None else v] for v in vals])
        return CategoricalArray([[v] for v in vals],
                                spec["cats"], spec["ordinal"])

    def compute(it, methods, columns, rows_of):
        """columns: list of (label, [input vectors],
        [templates]) -- one entry per output column block
        position; a named method uses the first input, a
        handle uses all (a template input reaches the
        handle as datetime/duration, step 1468).  Returns
        (blocks, labels): blocks[m] is a 2-D array groups
        x width for method m."""
        blocks, labels = [], []
        for kind, method in methods:
            rows_out = []
            width = None
            for rows in rows_of:
                row = []
                for label, inputs, templates in columns:
                    if kind == "name":
                        row.append(stat(
                            method, inputs[0][rows]
                            if rows else np.empty(0)))
                    else:
                        if not rows:
                            row.extend([np.nan] * (width or 1))
                            continue
                        # غلام (گام ۱۴۶۸): ورودی زمانی
                        # دستگیره همان نوع را می‌گیرد
                        args = [
                            tpl._spawn(
                                [[v[r]] for r in rows])
                            if tpl is not None else
                            v[rows].reshape(-1, 1)
                            for v, tpl in zip(inputs,
                                              templates)]
                        out = it.call_handle(method, args, 1)
                        if type(out) is not np.ndarray or \
                                out.dtype.kind not in "biuf" or \
                                out.ndim != 2 or \
                                out.shape[0] != 1:
                            err("groupsummary",
                                "دستگیرهٔ method خروجی عددی با "
                                "بُعد نخست 1 برمی‌گرداند")
                        if width is None:
                            width = out.shape[1]
                        elif out.shape[1] != width:
                            err("groupsummary",
                                "پهنای خروجی دستگیره برای همهٔ "
                                "گروه‌ها و ستون‌ها یکسان است")
                        row.extend(float(v) for v in out.ravel())
                rows_out.append(row)
            # empty groups before the first nonempty one were
            # filled with a guessed width; fix them now
            if kind == "handle" and width is not None:
                total = width * len(columns)
                rows_out = [[np.nan] * total
                            if len(r) != total else r
                            for r in rows_out]
            blocks.append(np.array(rows_out, dtype=float)
                          .reshape(len(rows_of), -1))
            labels.append(method if kind == "name" else None)
        return blocks, labels

    def finish_array(it, specs, combos, rows_of, blocks):
        B = np.hstack(blocks) if blocks else \
            np.empty((len(combos), 0))
        if len(specs) == 1:
            BG = bg_column(specs[0], combos, 0)
        else:
            BG = CellArray([[bg_column(spec, combos, j)
                             for j, spec in enumerate(specs)]])
        BC = np.array([[float(len(r))] for r in rows_of])
        return multi_out(it, [B, BG, BC])

    def array_form(it, a):
        # data columns
        cell_a = isinstance(a[0], CellArray)
        if cell_a:
            elements = []
            n = None
            for item in a[0].flat_column_major():
                m = numeric("groupsummary", item, "A") \
                    .astype(float)
                if m.ndim != 2:
                    err("groupsummary", "A ماتریس است")
                if n is None:
                    n = m.shape[0]
                elif m.shape[0] != n:
                    err("groupsummary",
                        "همهٔ عنصرهای سلول A هم‌سطرند")
                elements.append(m)
            if not elements:
                err("groupsummary", "A خالی است")
        else:
            A = numeric("groupsummary", a[0], "A").astype(float)
            if A.ndim != 2:
                err("groupsummary", "A بردار ستونی یا ماتریس است")
            n = A.shape[0]
            elements = [A]
        specs = grouping_specs(a[1], n)
        rest, opt_args = split_options(list(a[2:]))
        bins = None
        if rest and is_bins(rest[0]) and \
                parse_methods(rest[0]) is None:
            bins = rest.pop(0)
        if not rest:
            err("groupsummary",
                "B = groupsummary(A, groupvars, method)؛ "
                "method لازم است")
        methods = parse_methods(rest.pop(0))
        if methods is None:
            err("groupsummary",
                "method یکی از " + " و ".join(METHODS) +
                " و 'all' یا دستگیرهٔ تابع یا سلولی از آن‌هاست")
        if rest:
            err("groupsummary",
                "ورودی اضافی؛ datavars فقط برای جدول است: "
                "groupsummary(T, groupvars, method, datavars)")
        include_missing, include_empty, incl = parse_options(
            opt_args, bins is not None)
        if bins is not None:
            if isinstance(bins, CellArray):
                items = bins.flat_column_major()
                if len(items) != len(specs):
                    err("groupsummary",
                        "groupbins سلولی به شمار متغیرهای "
                        "گروه‌بندی عنصر می‌خواهد")
                specs = [apply_bins(s, b, incl, n, include_empty)
                         for s, b in zip(specs, items)]
            else:
                specs = [apply_bins(s, bins, incl, n, include_empty)
                         for s in specs]
        combos, rows_of = group_rows(specs, n, include_missing,
                                     include_empty)
        # columns: multi-input handle over cell A pairs the
        # columns of the elements; everything else runs per
        # data column.
        multi = cell_a and len(elements) > 1 and any(
            kind == "handle" and
            (handle_arity(m) or 1) == len(elements)
            for kind, m in methods)
        if multi:
            widths = {m.shape[1] for m in elements}
            if len(widths) != 1:
                err("groupsummary",
                    "عنصرهای سلول A برای دستگیرهٔ چندورودی "
                    "هم‌عرض‌اند")
            columns = [(None, [m[:, c] for m in elements],
                        [None] * len(elements))
                       for c in range(elements[0].shape[1])]
        else:
            columns = [(None, [m[:, c]], [None])
                       for m in elements
                       for c in range(m.shape[1])]
        blocks, _ = compute(it, methods, columns, rows_of)
        return finish_array(it, specs, combos, rows_of, blocks)

    def resolve_vars(T, arg, what):
        """Table variable selector -> list of column
        indices; -1 is a timetable's row times, selectable
        by its dimension name as a grouping variable
        (step 1468)."""
        t = text_of(arg)
        if t is not None:
            # غلام (گام ۱۴۶۸): نام بُعد زمان تایم‌تیبل
            # متغیر گروه‌بندی است، نه متغیر داده
            if what == "groupvars" and \
                    getattr(T, "is_timetable", False) and \
                    t == _mr._table_dimension_names(T)[0]:
                return [-1]
            if t not in T.names:
                err("groupsummary",
                    f"{what}: متغیر '{t}' در جدول نیست")
            return [T.names.index(t)]
        if isinstance(arg, (CellArray, StringArray)):
            items = arg.flat_column_major()
            if items and all(text_of(v) is not None
                             for v in items):
                return [resolve_vars(T, text_of(v), what)[0]
                        for v in items]
            err("groupsummary",
                f"{what} نام متغیر یا سلول نام‌هاست")
        if is_handle(arg):
            err("groupsummary",
                f"{what} با دستگیره و vartype و pattern "
                "پشتیبانی نمی‌شود؛ نام یا شمارهٔ متغیر بده")
        if isinstance(arg, np.ndarray) and \
                arg.dtype.kind == "b":
            return [i for i, v in enumerate(arg.ravel()) if v]
        a = numeric("groupsummary", arg, what)
        flat = a.ravel()
        if a.dtype.kind == "b":
            return [i for i, v in enumerate(flat) if v]
        idx = []
        for v in flat:
            if v != int(v) or not 1 <= int(v) <= len(T.names):
                err("groupsummary",
                    f"{what}: شمارهٔ متغیر میان 1 و "
                    f"{len(T.names)} است")
            idx.append(int(v) - 1)
        return idx

    def table_spec(T, idx):
        if idx == -1:
            col = T.rowtimes
            name = _mr._table_dimension_names(T)[0]
        else:
            col = T.cols[idx]
            name = T.names[idx]
        n = T.height
        parsed = column_values("groupsummary", col, n,
                               "متغیر گروه‌بندی")
        if parsed is None:
            err("groupsummary",
                f"متغیر گروه‌بندی '{name}' بردار عددی یا متنی "
                "یا رده‌ای تک‌ستونی است")
        return make_spec(parsed, name)

    def table_data_column(T, idx):
        """-> [(serial vector, template or None)]; a
        datetime/duration datavar keeps its template so
        the result column keeps the type (step 1468,
        formerly the ext_compat1290 intercept)."""
        col = T.cols[idx]
        if isinstance(col, np.ndarray) and \
                col.dtype.kind in "biuf" and col.ndim == 2:
            return [(col[:, c].astype(float), None)
                    for c in range(col.shape[1])]
        if isinstance(col, (DateTimeArray, DurationArray)) \
                and col.shape[1] == 1:
            return [(np.array([float(row[0])
                               for row in col.data]), col)]
        err("groupsummary",
            f"متغیر داده '{T.names[idx]}' عددی یا "
            "datetime/duration تک‌ستونی نیست")

    def table_form(it, a):
        T = a[0]
        # غلام (گام ۱۴۶۸): تایم‌تیبل هم می‌آید و خروجی
        # جدول است (سند)؛ گروه‌بندی با نام بُعد زمان
        if len(a) < 2:
            err("groupsummary",
                "G = groupsummary(T, groupvars[, method"
                "[, datavars]])")
        group_idx = resolve_vars(T, a[1], "groupvars")
        if not group_idx:
            err("groupsummary", "groupvars خالی است")
        specs = [table_spec(T, i) for i in group_idx]
        rest, opt_args = split_options(list(a[2:]))
        bins = None
        if rest and is_bins(rest[0]) and \
                parse_methods(rest[0]) is None:
            bins = rest.pop(0)
        methods = []
        datavars = None
        if rest:
            methods = parse_methods(rest[0])
            if methods is None:
                err("groupsummary",
                    "method یکی از " + " و ".join(METHODS) +
                    " و 'all' یا دستگیرهٔ تابع یا سلولی از "
                    "آن‌هاست")
            rest = rest[1:]
        if rest:
            datavars = rest.pop(0)
        if rest:
            err("groupsummary", "ورودی اضافی داده شد")
        include_missing, include_empty, incl = parse_options(
            opt_args, bins is not None)
        binned = bins is not None
        if binned:
            if isinstance(bins, CellArray):
                items = bins.flat_column_major()
                if len(items) != len(specs):
                    err("groupsummary",
                        "groupbins سلولی به شمار متغیرهای "
                        "گروه‌بندی عنصر می‌خواهد")
                specs = [apply_bins(s, b, incl, T.height,
                                 include_empty)
                         for s, b in zip(specs, items)]
            else:
                specs = [apply_bins(s, bins, incl, T.height,
                                 include_empty)
                         for s in specs]
        combos, rows_of = group_rows(specs, T.height,
                                     include_missing,
                                     include_empty)
        names, cols = [], []
        for j, spec in enumerate(specs):
            # غلام (گام ۱۴۶۸): نام ستون بازه <unit>_<var>
            # یا disc_<var> است و apply_bins تعیینش می‌کند
            names.append(spec.get("bin_name")
                         or spec.get("name"))
            cols.append(bg_column(spec, combos, j))
        names.append("GroupCount")
        cols.append(np.array([[float(len(r))] for r in rows_of]))
        if methods:
            # data columns: (label, [input vectors])
            handle_only = len(methods) == 1 and \
                methods[0][0] == "handle"
            arity = handle_arity(methods[0][1]) \
                if handle_only else None
            if handle_only and arity and arity > 1:
                if datavars is None or not isinstance(
                        datavars, CellArray):
                    err("groupsummary",
                        "دستگیرهٔ چندورودی datavars سلولی "
                        "می‌خواهد، یک عنصر برای هر ورودی")
                items = datavars.flat_column_major()
                if len(items) != arity:
                    err("groupsummary",
                        "datavars سلولی به شمار ورودی‌های "
                        "دستگیره عنصر می‌خواهد")
                var_lists = [resolve_vars(T, item, "datavars")
                             for item in items]
                if len({len(v) for v in var_lists}) != 1:
                    err("groupsummary",
                        "عنصرهای datavars هم‌طول‌اند تا جفت‌جفت "
                        "اجرا شوند")
                columns = []
                for pos in range(len(var_lists[0])):
                    inputs, labels, templates = [], [], []
                    for vl in var_lists:
                        vecs = table_data_column(T, vl[pos])
                        if len(vecs) != 1:
                            err("groupsummary",
                                "متغیر دادهٔ دستگیرهٔ چندورودی "
                                "تک‌ستونی است")
                        inputs.append(vecs[0][0])
                        templates.append(vecs[0][1])
                        labels.append(T.names[vl[pos]])
                    columns.append(("_".join(labels), inputs,
                                    templates))
            else:
                if datavars is None:
                    data_idx = [i for i in range(len(T.names))
                                if i not in group_idx and
                                (isinstance(T.cols[i],
                                            np.ndarray)
                                 and T.cols[i].dtype.kind
                                 in "biuf"
                                 or isinstance(
                                     T.cols[i],
                                     (DateTimeArray,
                                      DurationArray)))]
                else:
                    data_idx = resolve_vars(T, datavars,
                                            "datavars")
                columns = []
                for i in data_idx:
                    for vec, tpl in table_data_column(T, i):
                        columns.append((T.names[i], [vec],
                                        [tpl]))
            # غلام (گام ۱۴۶۸): روش نامعتبر بر datavar
            # زمانی خطای نام‌دار است، نه عدد سریالی خاموش
            for kind, method in methods:
                if kind != "name":
                    continue
                for _label, _inputs, templates in columns:
                    tpl = templates[0]
                    if tpl is None:
                        continue
                    allowed = ("mean", "min", "max",
                               "median", "mode",
                               "nummissing", "numunique") \
                        if isinstance(tpl, DateTimeArray) \
                        else METHODS
                    if method not in allowed:
                        err("groupsummary",
                            f"روش '{method}' بر متغیر دادهٔ "
                            f"{'datetime' if isinstance(tpl, DateTimeArray) else 'duration'} "
                            "تعریف نشده است")
            blocks, _ = compute(it, methods, columns, rows_of)
            fun_no = 0
            for (kind, method), block in zip(methods, blocks):
                if kind == "handle":
                    fun_no += 1
                    prefix = f"fun{fun_no}"
                else:
                    prefix = method
                width = block.shape[1] // max(len(columns), 1) \
                    if columns else 0
                for label, _inputs, _tpls in columns:
                    for _ in range(width):
                        names.append(f"{prefix}_{label}")
                for c in range(block.shape[1]):
                    tpl = columns[c // width][2][0] \
                        if width else None
                    if kind == "name" and tpl is not None \
                            and method not in (
                                "nummissing", "numunique",
                                "nnz"):
                        cols.append(tpl._spawn(
                            [[v] for v in block[:, c]]))
                    else:
                        cols.append(block[:, [c]])
        return multi_out(it, [TableArray(names, cols)])

    def groupsummary(it, a):
        if not a:
            err("groupsummary",
                "groupsummary(A, groupvars, method) یا "
                "groupsummary(T, groupvars, method, datavars)")
        if isinstance(a[0], TableArray):
            return table_form(it, a)
        if len(a) < 3:
            err("groupsummary",
                "B = groupsummary(A, groupvars, method)؛ "
                "method برای آرایه لازم است")
        return array_form(it, a)

    return {
        "discretize": (
            discretize,
            "Y = discretize(X, edges) | discretize(X, N) | "
            "discretize(X, edges, values) | discretize(X, "
            "edges, 'categorical'[, catnames])\n"
            "هر عنصر X در بازهٔ [edges(i), edges(i+1)) "
            "می‌نشیند (بازهٔ آخر بسته) و شمارهٔ بازه، یا "
            "values(i)، یا ردهٔ ترتیبی برمی‌گردد؛ بیرون از "
            "بازه‌ها و NaN مقدار NaN یا <undefined> می‌گیرند. "
            "با N لبه‌ها هم‌پهنا میان کمینه و بیشینهٔ X "
            "ساخته می‌شوند و [Y, E] لبه‌ها را نیز می‌دهد. "
            "'IncludedEdge','right' بازه‌ها را "
            "(edges(i), edges(i+1)] می‌کند (بازهٔ نخست بسته).\n"
            "مثال: Y = discretize([0.5 1.5 9], [0 1 2], [10 20])",
            (-1, 2), CAT),
        "groupsummary": (
            groupsummary,
            "B = groupsummary(A, groupvars, method) | "
            "[B, BG, BC] = groupsummary(A, groupvars, "
            "groupbins, method) | G = groupsummary(T, "
            "groupvars, method, datavars)\n"
            "خلاصهٔ گروهی به قرارداد متلب: گروه‌ها ترکیب‌های "
            "یکتای مرتبِ متغیرهای گروه‌بندی‌اند و هر سطر "
            "خروجی یک گروه است. روش‌ها 'sum' و 'mean' و "
            "'median' و 'mode' و 'var' و 'std' و 'min' و "
            "'max' و 'range' و 'nummissing' و 'numunique' و "
            "'nnz' و 'all'، سلولی از روش‌ها، یا دستگیرهٔ تابع "
            "(NaN در روش‌های نامی حذف می‌شود، در دستگیره نه). "
            "groupbins لبه‌ها یا شمار بازه‌ها یا 'none' یا "
            "واحد وقت و لبه و پهنای زمانی است؛ "
            "'IncludeMissingGroups' و 'IncludeEmptyGroups' و "
            "'IncludedEdge' نیز هست. صورت جدولی جدول با "
            "GroupCount و ستون‌های <method>_<var> می‌دهد و "
            "datavars فقط مال جدول است.\n"
            "مثال: [B, BG, BC] = groupsummary([1;2;3;4], "
            "[1;1;2;2], 'mean')",
            (-1, 3), CAT),
    }
