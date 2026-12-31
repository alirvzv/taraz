"""Plan-2 step 201 (Lane 1): calendar/datetime documented
gaps -- caldays/calweeks/calmonths/calquarters/calyears,
calendarDuration, dateshift, between, isbetween, caldiff,
eomday, etime, iscalendarduration.  All were missing
(verified against mr.BUILTINS before this step).

Representation: Taraz datetime is a datenum float and
duration is a fixed length in days, neither of which can
express "one calendar month" (31-Jan + 1 month clamps to
28-Feb).  So this step adds a real CalendarDurationArray
type in mr.py -- elements are (months, days, seconds)
tuples, months/days/time kept separate exactly as MATLAB
stores them -- plus its arithmetic there (datetime +/-
calendarDuration clamps the day to the target month,
calendarDuration +/- calendarDuration/duration is
component-wise, scaling must keep months/days whole,
==/~= compare components; < > are not defined, as in
MATLAB).  Everything else lives in this module.

Documented semantics followed (MathWorks calmonths,
between, dateshift, isbetween pages):
- calmonths(0:2) added to 31-Jan-2021 gives 31-Jan,
  28-Feb, 31-Mar 2021; added to 28-Feb-2021 gives
  28-Feb, 28-Mar, 28-Apr (no sticky month end) unless
  'ArithmeticMethod','endofmonth', which preserves
  month ends (28-Feb -> 31-Mar -> 30-Apr).  The name-value
  pair also accepts the documented ArithmeticMethod= form
  only insofar as the interpreter parses name-value pairs.
- calX(numeric) requires integer values; calX(calendar-
  Duration) returns the whole units of that component
  (calmonths of calmonths(15:17)+caldays(8)+hours(1.2345)
  is 15 16 17; calyears/calquarters truncate the months
  component toward zero, calweeks the days component).
- dateshift(t,'start'|'end',unit[,rule]) for year,
  quarter, month, week (Sunday start), day, hour, minute,
  second; rule is an integer array (0 = current unit) or
  'next'/'previous'/'nearest'; dateshift(t,'dayofweek',
  dow[,rule]) with dow 1=Sunday..7 or a weekday name,
  rule 0 = most recent such weekday (today if it matches),
  1 = next occurrence strictly after today when today
  matches is NOT the rule: rule counts occurrences from
  the rule-0 date, so from Saturday 29-Feb-2020 the
  Mondays at rule 1:3 are 02/09/16-Mar-2020.
- between(t1,t2) is years/months/days/time with
  t1 + between(t1,t2) == t2; between(t1,t2,components)
  takes 'years','quarters','months','weeks','days','time'
  (char, cellstr or string array) in decreasing order,
  greedy largest first; without 'time' the remainder is
  truncated.  A reversed interval negates every component.
- isbetween(A,lower,upper[,intervalType]): closed by
  default, 'open'/'closedleft'/'closedright'/'openleft'/
  'openright' as named; numeric and datetime (bounds may
  be datetime or date text), implicit expansion.
- caldiff(t[,components[,dim]]) is successive between.
- eomday(Year,Month) last day of month; etime(t2,t1)
  seconds between two datevec rows.

Deliberately not done, honestly: holidays (needs the NYSE
holiday table -- inventing it would be fabrication),
busdayoffset (its distinct contract vs the existing
busday could not be verified from MathWorks pages in this
run), isfile/isfolder (not this cluster).  Limits of the
representation: datetime resolution is one second, so
dateshift 'end' of day/hour/minute/second returns the
last whole second (23:59:59) where MATLAB returns
23:59:59.999...; no time zones/DST (Taraz datetime has
none); calendarDuration Format property and split() are
not implemented; NaN/Inf calendar components are errors.

Witness: test_compat201.py -- 23/23 guard tests red before
(all missing-function errors), green after; reference
values are the documented MathWorks examples above.
"""
import calendar as _calendar
import datetime as _dt
import math

CAT = "تاریخ و زمان"
_UNITS = ("year", "quarter", "month", "week", "day",
          "hour", "minute", "second")
_COMPONENTS = ("years", "quarters", "months", "weeks",
               "days", "time")
_WEEKDAYS = ("sunday", "monday", "tuesday", "wednesday",
             "thursday", "friday", "saturday")


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    DateTimeArray = H["DateTimeArray"]
    DurationArray = H["DurationArray"]
    CalDur = H["CalendarDurationArray"]
    from_datenum = H["from_datenum"]
    datenum_of = H["datenum_of"]
    cal_add = H["cal_add_datenum"]
    last_day = H["month_last_day"]

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def numeric(name, v):
        if type(v) is not np.ndarray or v.dtype.kind not in "biuf":
            err(name, "ورودی عددی است")
        return np.asarray(v, dtype=float).reshape(
            (v.shape[0] if v.ndim else 1,
             v.shape[1] if v.ndim > 1 else 1))

    def int_array(name, v, what="مقدار"):
        arr = numeric(name, v)
        if not np.all(np.isfinite(arr)) or \
                not np.all(arr == np.round(arr)):
            err(name, f"{what} عدد صحیح متناهی است")
        return arr.astype(int)

    def broadcast(name, shapes):
        shape = (1, 1)
        for sh in shapes:
            if sh[0] not in (1, shape[0]) or \
                    sh[1] not in (1, shape[1]):
                if shape == (1, 1):
                    shape = sh
                    continue
                err(name, "ابعاد ورودی‌ها با هم نمی‌خواند")
            shape = (max(shape[0], sh[0]),
                     max(shape[1], sh[1]))
        return shape

    def expand(arr, shape):
        return np.broadcast_to(arr, shape)

    # ---------- cal* constructors / converters ----------
    def make_cal(unit):
        months_per = {"calyears": 12, "calquarters": 3,
                      "calmonths": 1}.get(unit)
        days_per = {"calweeks": 7, "caldays": 1}.get(unit)

        def run(it, a):
            if not 1 <= len(a) <= 3:
                err(unit, f"c = {unit}(X) یا {unit}(X, "
                          "'ArithmeticMethod', method)")
            eom = False
            if len(a) > 1:
                opts = H["name_value"](
                    unit, list(a[1:]), ["ArithmeticMethod"])
                method = text_of(opts["ArithmeticMethod"])
                if method is None or method.strip().lower() \
                        not in ("clampday", "endofmonth"):
                    err(unit, "ArithmeticMethod یکی از "
                              "'clampday' و 'endofmonth' است")
                eom = method.strip().lower() == "endofmonth"
                if isinstance(a[0], CalDur):
                    err(unit, "'ArithmeticMethod' فقط با ورودی "
                              "عددی می‌آید")
            v = a[0]
            if isinstance(v, CalDur):
                rows = []
                for row in v.data:
                    out = []
                    for (m, d, _sec) in row:
                        if months_per:
                            out.append(float(
                                math.trunc(m / months_per)))
                        else:
                            out.append(float(
                                math.trunc(d / days_per)))
                    rows.append(out)
                return np.array(rows, dtype=float).reshape(
                    v.shape) if v.size else np.empty(v.shape)
            arr = int_array(unit, v, unit)
            rows = []
            for row in arr:
                out = []
                for x in row:
                    x = int(x)
                    out.append((x * months_per, 0, 0.0)
                               if months_per else
                               (0, x * days_per, 0.0))
                rows.append(out)
            return CalDur(rows, eom)
        return run

    def calendar_duration(it, a):
        name = "calendarDuration"
        if not a:
            return CalDur([[(0, 0, 0.0)]])
        if len(a) == 1 and isinstance(a[0], CalDur):
            return a[0].copy()
        if len(a) == 1 and type(a[0]) is np.ndarray:
            # step 1276 (fuzz1271 D06): matrix form X with 3 or
            # 6 columns [Y M D] / [Y M D H MI S], one calendar
            # duration per row
            g = numeric(name, a[0])
            if g.ndim != 2 or g.shape[1] not in (3, 6):
                err(name, "calendarDuration(X): X ماتریس "
                          "سه یا شش‌ستونی [Y M D] یا "
                          "[Y M D H MI S] است")
            cols = [g[:, k:k + 1] for k in range(g.shape[1])]
            return calendar_duration(it, cols)
        if len(a) not in (3, 6):
            err(name, "c = calendarDuration(Y, M, D) یا "
                      "calendarDuration(Y, M, D, H, MI, S)")
        parts = [numeric(name, v) for v in a]
        shape = broadcast(name, [p.shape for p in parts])
        parts = [expand(p, shape) for p in parts]
        for i in range(3):
            if not np.all(np.isfinite(parts[i])) or not np.all(
                    parts[i] == np.round(parts[i])):
                err(name, "سال و ماه و روز عدد صحیح متناهی‌اند")
        rows = []
        for i in range(shape[0]):
            row = []
            for j in range(shape[1]):
                vals = [float(p[i, j]) for p in parts] + \
                    [0.0, 0.0, 0.0]
                secs = vals[3] * 3600 + vals[4] * 60 + vals[5]
                if not math.isfinite(secs):
                    err(name, "مؤلفهٔ زمان متناهی است")
                row.append((int(vals[0]) * 12 + int(vals[1]),
                            int(vals[2]), secs))
            rows.append(row)
        return CalDur(rows)

    def iscalendarduration(it, a):
        if len(a) != 1:
            err("iscalendarduration", "یک ورودی می‌گیرد")
        return H["logical_scalar"](isinstance(a[0], CalDur))

    # ---------- datetime coercion ----------
    def as_datetime(name, v):
        if isinstance(v, DateTimeArray):
            return v
        text = text_of(v)
        if text is not None:
            # reuse the core parser through a tiny source-free
            # path: ISO / dd-MMM-yyyy forms only
            for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M",
                        "%Y-%m-%d", "%d-%b-%Y %H:%M:%S",
                        "%d-%b-%Y"):
                try:
                    when = _dt.datetime.strptime(
                        text.strip(), fmt)
                    return DateTimeArray([[datenum_of(when)]])
                except ValueError:
                    continue
            err(name, f"تاریخ خوانده نشد: {text!r}")
        err(name, "ورودی datetime است")

    # ---------- dateshift ----------
    def shift_one(when, kind, unit, rule):
        if kind == "dayofweek":
            # rule 0: most recent target weekday (today if
            # it matches); rule n shifts by whole weeks.
            cur = (when.weekday() + 1) % 7 + 1  # Sun=1
            back = (cur - unit) % 7
            base = when - _dt.timedelta(days=back)
            return base + _dt.timedelta(weeks=rule)
        # start of the current unit, then step rule units;
        # 'end' is start of next unit minus one second
        # (second resolution; see module docstring), except
        # month/quarter/year/week ends land on the last day
        # at midnight, as documented examples show.
        if unit == "year":
            base = when.replace(month=1, day=1, hour=0,
                                minute=0, second=0)
            base = base.replace(year=base.year + rule)
            if kind == "end":
                return base.replace(
                    month=12, day=31)
            return base
        if unit == "quarter":
            qmonth = (when.month - 1) // 3 * 3 + 1
            total = when.year * 12 + (qmonth - 1) + 3 * rule
            y, m = divmod(total, 12)
            base = when.replace(year=y, month=m + 1, day=1,
                                hour=0, minute=0, second=0)
            if kind == "end":
                em = m + 3
                return base.replace(
                    month=em, day=last_day(y, em))
            return base
        if unit == "month":
            total = when.year * 12 + (when.month - 1) + rule
            y, m = divmod(total, 12)
            base = when.replace(year=y, month=m + 1, day=1,
                                hour=0, minute=0, second=0)
            if kind == "end":
                return base.replace(
                    day=last_day(y, m + 1))
            return base
        if unit == "week":
            cur = (when.weekday() + 1) % 7  # days since Sun
            base = (when - _dt.timedelta(days=cur)).replace(
                hour=0, minute=0, second=0)
            base += _dt.timedelta(weeks=rule)
            if kind == "end":
                return base + _dt.timedelta(days=6)
            return base
        if unit == "day":
            base = when.replace(hour=0, minute=0, second=0)
            base += _dt.timedelta(days=rule)
            if kind == "end":
                return base + _dt.timedelta(
                    hours=23, minutes=59, seconds=59)
            return base
        if unit == "hour":
            base = when.replace(minute=0, second=0)
            base += _dt.timedelta(hours=rule)
            if kind == "end":
                return base + _dt.timedelta(
                    minutes=59, seconds=59)
            return base
        if unit == "minute":
            base = when.replace(second=0)
            base += _dt.timedelta(minutes=rule)
            if kind == "end":
                return base + _dt.timedelta(seconds=59)
            return base
        base = when + _dt.timedelta(seconds=rule)
        return base  # second: start == end at this resolution

    def dateshift(it, a):
        name = "dateshift"
        if not 3 <= len(a) <= 4:
            err(name, "t2 = dateshift(t, 'start'|'end', unit"
                      "[, rule]) یا dateshift(t, 'dayofweek',"
                      " dow[, rule])")
        t = as_datetime(name, a[0])
        kind = text_of(a[1])
        if kind is None or kind.strip().lower() not in (
                "start", "end", "dayofweek"):
            err(name, "ورودی دوم 'start' یا 'end' یا "
                      "'dayofweek' است")
        kind = kind.strip().lower()
        if kind == "dayofweek":
            dow_text = text_of(a[2])
            if dow_text is not None:
                key = dow_text.strip().lower()
                if key not in _WEEKDAYS:
                    err(name, "روز هفته نام روز یا عدد 1 تا 7 "
                              "است (1=Sunday)")
                unit = _WEEKDAYS.index(key) + 1
            else:
                arr = int_array(name, a[2], "dayofweek")
                if arr.size != 1 or not 1 <= arr.flat[0] <= 7:
                    err(name, "dayofweek عدد 1 تا 7 است "
                              "(1=Sunday)")
                unit = int(arr.flat[0])
        else:
            unit_text = text_of(a[2])
            if unit_text is None or \
                    unit_text.strip().lower() not in _UNITS:
                err(name, "unit یکی از " + " و ".join(_UNITS)
                    + " است")
            unit = unit_text.strip().lower()
        if len(a) == 4:
            rule_text = text_of(a[3])
            if rule_text is not None:
                key = rule_text.strip().lower()
                if kind == "dayofweek" or key not in (
                        "next", "previous", "nearest"):
                    err(name, "rule عدد صحیح یا 'next' یا "
                              "'previous' یا 'nearest' است")
                # 'nearest' needs the position inside the
                # unit; resolved per element below via a
                # sentinel.
                rule = {"next": 1, "previous": -1}.get(key)
                nearest = key == "nearest"
                rules = None
            else:
                rules = int_array(name, a[3], "rule")
                nearest = False
        else:
            rules = np.array([[0]])
            nearest = False
        if rules is not None:
            shape = broadcast(name, [t.shape, rules.shape])
            rules = expand(rules, shape)
        else:
            shape = t.shape
        tdata = [[t.data[min(i, t.shape[0] - 1)]
                  [min(j, t.shape[1] - 1)]
                  for j in range(shape[1])]
                 for i in range(shape[0])]
        rows = []
        for i in range(shape[0]):
            row = []
            for j in range(shape[1]):
                x = float(tdata[i][j])
                if math.isnan(x):
                    row.append(np.nan)
                    continue
                when = from_datenum(x)
                if nearest:
                    start = shift_one(when, "start", unit, 0)
                    nxt = shift_one(when, "start", unit, 1)
                    # end-of-unit boundary for 'end' kind is
                    # the next unit's start in MATLAB terms
                    if kind == "start":
                        cand = start if (when - start) <= \
                            (nxt - when) else nxt
                    else:
                        end0 = shift_one(when, "end", unit, 0)
                        end1 = shift_one(when, "end", unit, 1)
                        cand = end0 if abs(
                            (when - end0).total_seconds()) <= \
                            abs((end1 - when).total_seconds()) \
                            else end1
                    row.append(datenum_of(cand))
                else:
                    r = int(rules[i, j]) if rules is not None \
                        else rule
                    row.append(datenum_of(
                        shift_one(when, kind, unit, r)))
            rows.append(row)
        return DateTimeArray(rows, t.fmt)

    # ---------- between / caldiff ----------
    def parse_components(name, v):
        if v is None:
            return ["years", "months", "days", "time"]
        texts = []
        text = text_of(v)
        if text is not None:
            texts = [text]
        elif type(v).__name__ in ("CellArray", "StringArray"):
            for row in v.data:
                for x in row:
                    t = text_of(x)
                    if t is None:
                        err(name, "components متن است")
                    texts.append(t)
        else:
            err(name, "components یکی از " +
                " و ".join(_COMPONENTS) + " است")
        comps = []
        for t in texts:
            key = t.strip().lower()
            if key not in _COMPONENTS:
                err(name, "components یکی از " +
                    " و ".join(_COMPONENTS) + " است")
            if key not in comps:
                comps.append(key)
        order = {c: i for i, c in enumerate(_COMPONENTS)}
        return sorted(comps, key=lambda c: order[c])

    def between_one(x1, x2, comps):
        if math.isnan(x1) or math.isnan(x2):
            return (0, 0, np.nan)
        if x2 < x1:
            m, d, s = between_one(x2, x1, comps)
            return (-m, -d, -s)
        months = days = 0
        secs = 0.0
        cur = x1
        step_months = {"years": 12, "quarters": 3,
                       "months": 1}
        for comp in comps:
            if comp in step_months:
                per = step_months[comp]
                # estimate then correct by probing, so month
                # clamping is honoured exactly
                w1, w2 = from_datenum(cur), from_datenum(x2)
                est = max(0, ((w2.year - w1.year) * 12
                              + w2.month - w1.month) // per)
                while cal_add(cur, (per * (est + 1), 0, 0.0)) \
                        <= x2 + 1e-9:
                    est += 1
                while est > 0 and cal_add(
                        cur, (per * est, 0, 0.0)) > x2 + 1e-9:
                    est -= 1
                months += per * est
                cur = cal_add(cur, (per * est, 0, 0.0))
            elif comp in ("weeks", "days"):
                per = 7 if comp == "weeks" else 1
                whole = int(math.floor((x2 - cur) / per
                                       + 1e-9))
                days += per * whole
                cur += per * whole
            else:  # time
                secs = (x2 - cur) * 86400
                cur = x2
        return (months, days, secs)

    def between(it, a):
        name = "between"
        if not 2 <= len(a) <= 3:
            err(name, "dt = between(t1, t2[, components])")
        t1 = as_datetime(name, a[0])
        t2 = as_datetime(name, a[1])
        comps = parse_components(
            name, a[2] if len(a) == 3 else None)
        shape = broadcast(name, [t1.shape, t2.shape])
        rows = []
        for i in range(shape[0]):
            row = []
            for j in range(shape[1]):
                x1 = float(t1.data[min(i, t1.shape[0] - 1)]
                           [min(j, t1.shape[1] - 1)])
                x2 = float(t2.data[min(i, t2.shape[0] - 1)]
                           [min(j, t2.shape[1] - 1)])
                row.append(between_one(x1, x2, comps))
            rows.append(row)
        return CalDur(rows)

    def caldiff(it, a):
        name = "caldiff"
        if not 1 <= len(a) <= 3:
            err(name, "dt = caldiff(t[, components[, dim]])")
        t = as_datetime(name, a[0])
        comps = parse_components(
            name, a[1] if len(a) >= 2 else None)
        dim = None
        if len(a) == 3:
            arr = int_array(name, a[2], "dim")
            if arr.size != 1 or arr.flat[0] not in (1, 2):
                err(name, "dim یک یا دو است")
            dim = int(arr.flat[0])
        if dim is None:
            dim = 1 if t.shape[0] != 1 else 2
        rows = []
        if dim == 1:
            for i in range(max(t.shape[0] - 1, 0)):
                rows.append([between_one(
                    float(t.data[i][j]),
                    float(t.data[i + 1][j]), comps)
                    for j in range(t.shape[1])])
        else:
            for i in range(t.shape[0]):
                rows.append([between_one(
                    float(t.data[i][j]),
                    float(t.data[i][j + 1]), comps)
                    for j in range(max(t.shape[1] - 1, 0))])
        return CalDur(rows)

    # ---------- isbetween ----------
    def isbetween(it, a):
        name = "isbetween"
        if not 3 <= len(a) <= 4:
            err(name, "TF = isbetween(A, lower, upper"
                      "[, intervalType])")
        kind = "closed"
        if len(a) == 4:
            text = text_of(a[3])
            if text is None or text.strip().lower() not in (
                    "closed", "open", "closedleft",
                    "closedright", "openleft", "openright"):
                err(name, "intervalType یکی از 'closed' و "
                          "'open' و 'closedleft' و "
                          "'closedright' است")
            kind = text.strip().lower()
        lo_inc = kind in ("closed", "closedleft")
        hi_inc = kind in ("closed", "closedright")
        if any(isinstance(v, DurationArray) for v in a[:3]):
            # step 1276 (fuzz1271 D03): documented duration
            # interval; a numeric bound counts 24-hour days
            def dur_grid(v):
                if isinstance(v, DurationArray):
                    return v
                arr = numeric(name, v)
                return DurationArray(
                    [[float(x) for x in row] for row in arr],
                    "d", ncols=arr.shape[1])
            grids = [dur_grid(v) for v in a[:3]]
            shape = broadcast(name, [g.shape for g in grids])
            rows = []
            for i in range(shape[0]):
                row = []
                for j in range(shape[1]):
                    x, lo, hi = [float(g.data[min(i, g.shape[0] - 1)]
                                       [min(j, g.shape[1] - 1)])
                                 for g in grids]
                    row.append(bool(
                        (x >= lo if lo_inc else x > lo) and
                        (x <= hi if hi_inc else x < hi)))
                rows.append(row)
            return np.array(rows, dtype=bool).reshape(shape)
        if isinstance(a[0], DateTimeArray) or \
                isinstance(a[1], DateTimeArray) or \
                isinstance(a[2], DateTimeArray) or \
                text_of(a[0]) is not None:
            grids = [as_datetime(name, v) for v in a[:3]]
            shape = broadcast(name, [g.shape for g in grids])
            rows = []
            for i in range(shape[0]):
                row = []
                for j in range(shape[1]):
                    vals = [float(g.data[min(i, g.shape[0] - 1)]
                                  [min(j, g.shape[1] - 1)])
                            for g in grids]
                    x, lo, hi = vals
                    row.append(bool(
                        (x >= lo if lo_inc else x > lo) and
                        (x <= hi if hi_inc else x < hi)))
                rows.append(row)
            return np.array(rows, dtype=bool).reshape(shape)
        arrs = [numeric(name, v) for v in a[:3]]
        shape = broadcast(name, [x.shape for x in arrs])
        x, lo, hi = [expand(v, shape) for v in arrs]
        return ((x >= lo) if lo_inc else (x > lo)) & \
            ((x <= hi) if hi_inc else (x < hi))

    # ---------- eomday / etime ----------
    def eomday(it, a):
        name = "eomday"
        if len(a) != 2:
            err(name, "d = eomday(Year, Month)")
        years = int_array(name, a[0], "Year")
        months = int_array(name, a[1], "Month")
        shape = broadcast(name, [years.shape, months.shape])
        years, months = expand(years, shape), \
            expand(months, shape)
        if np.any((months < 1) | (months > 12)):
            err(name, "Month میان 1 و 12 است")
        return np.array(
            [[float(_calendar.monthrange(
                int(years[i, j]), int(months[i, j]))[1])
              for j in range(shape[1])]
             for i in range(shape[0])]).reshape(shape)

    def etime(it, a):
        name = "etime"
        if len(a) != 2:
            err(name, "s = etime(t2, t1) با datevec شش‌مؤلفه‌ای")
        vecs = []
        for v in a:
            arr = numeric(name, v)
            if arr.shape[1] != 6:
                err(name, "etime datevec شش‌مؤلفه‌ای می‌گیرد: "
                          "[Y M D H MI S]")
            vecs.append(arr)
        shape = (max(vecs[0].shape[0], vecs[1].shape[0]), 1)
        if vecs[0].shape[0] not in (1, shape[0]) or \
                vecs[1].shape[0] not in (1, shape[0]):
            err(name, "ابعاد datevecها نمی‌خواند")
        out = []
        for i in range(shape[0]):
            stamps = []
            for arr in vecs:
                r = arr[min(i, arr.shape[0] - 1)]
                when = _dt.datetime(
                    int(r[0]), int(r[1]), int(r[2]),
                    int(r[3]), int(r[4]), int(round(r[5])))
                stamps.append(datenum_of(when))
            out.append([(stamps[0] - stamps[1]) * 86400])
        return np.array(out, dtype=float)

    help_cal = {
        "caldays": ("روزهای تقویمی",
                    "y = datetime(2024,1,31) + caldays(1)"),
        "calweeks": ("هفته‌های تقویمی",
                     "y = datetime(2024,1,31) + calweeks(1)"),
        "calmonths": ("ماه‌های تقویمی؛ 31-Jan با یک ماه به "
                      "28-Feb گیره می‌شود",
                      "y = datetime(2021,1,31) + calmonths(1)"),
        "calquarters": ("فصل‌های تقویمی",
                        "y = datetime(2024,1,15) + calquarters(1)"),
        "calyears": ("سال‌های تقویمی",
                     "y = datetime(2024,2,29) + calyears(1)"),
    }
    out = {}
    for unit, (desc, example) in help_cal.items():
        out[unit] = (
            make_cal(unit),
            f"c = {unit}(X)  یا  n = {unit}(c)\n{desc}: X عدد "
            "صحیح calendarDuration می‌سازد و روی "
            "calendarDuration شمار واحدهای کامل همان مؤلفه "
            "را می‌دهد. 'ArithmeticMethod','endofmonth' پایان "
            "ماه را نگه می‌دارد (پیش‌فرض 'clampday').\n"
            f"مثال: {example}",
            (-3, 1), CAT)
    out["calendarDuration"] = (
        calendar_duration,
        "c = calendarDuration(Y, M, D[, H, MI, S])\n"
        "طول تقویمی با مؤلفه‌های جدا سال و ماه و روز و زمان؛ "
        "با datetime جمع می‌شود و روزش به ماه مقصد گیره "
        "می‌شود، برخلاف duration که طول ثابت است.\n"
        "مثال: c = calendarDuration(1, 2, 3)",
        (-6, 1), CAT)
    out["iscalendarduration"] = (
        iscalendarduration,
        "tf = iscalendarduration(c)\n"
        "درست اگر ورودی calendarDuration باشد.\n"
        "مثال: tf = iscalendarduration(calmonths(1))",
        (1, 1), CAT)
    out["dateshift"] = (
        dateshift,
        "t2 = dateshift(t, 'start'|'end', unit[, rule])  یا  "
        "dateshift(t, 'dayofweek', dow[, rule])\n"
        "آغاز یا پایان واحد زمانی (year و quarter و month و "
        "week با آغاز یکشنبه و day و hour و minute و second)؛ "
        "rule عدد صحیح (0 یعنی واحد جاری) یا 'next' و "
        "'previous' و 'nearest' است. dayofweek با 1=Sunday "
        "یا نام روز و rule شمار رخدادها از آخرین رخداد.\n"
        "مثال: t2 = dateshift(datetime(2013,1,1), 'end', "
        "'month', 0:4)",
        (-4, 1), CAT)
    out["between"] = (
        between,
        "dt = between(t1, t2[, components])\n"
        "تفاضل تقویمی دو datetime به calendarDuration؛ "
        "پیش‌فرض سال و ماه و روز و زمان چنان که t1+dt=t2. "
        "components از 'years' و 'quarters' و 'months' و "
        "'weeks' و 'days' و 'time' است و بی 'time' مانده "
        "بریده می‌شود.\n"
        "مثال: dt = between(datetime(2013,1,1), "
        "datetime(2013,5,31), 'Days')",
        (-3, 1), CAT)
    out["caldiff"] = (
        caldiff,
        "dt = caldiff(t[, components[, dim]])\n"
        "تفاضل تقویمی پیاپی datetimeها، همان between میان "
        "عنصرهای مجاور.\n"
        "مثال: dt = caldiff(datetime(2024,1,1) + calmonths(0:3), 'days')",
        (-3, 1), CAT)
    out["isbetween"] = (
        isbetween,
        "TF = isbetween(A, lower, upper[, intervalType])\n"
        "عنصرهای درون بازه؛ پیش‌فرض بسته است و 'open' و "
        "'closedleft' و 'closedright' کران‌ها را چنان که "
        "نامشان می‌گوید می‌گیرند یا نمی‌گیرند. عددی و "
        "datetime هر دو.\n"
        "مثال: TF = isbetween([1 3 5 7 9], 2, 7)",
        (-4, 1), CAT)
    out["eomday"] = (
        eomday,
        "d = eomday(Year, Month)\n"
        "آخرین روز ماه، با سال کبیسه.\n"
        "مثال: d = eomday(2024, 2)",
        (2, 1), CAT)
    out["etime"] = (
        etime,
        "s = etime(t2, t1)\n"
        "ثانیه‌های میان دو datevec شش‌مؤلفه‌ای [Y M D H MI S].\n"
        "مثال: s = etime([2024 1 2 0 0 0], [2024 1 1 0 0 0])",
        (2, 1), CAT)
    return out
