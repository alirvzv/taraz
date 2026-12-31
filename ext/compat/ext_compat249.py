"""Plan-2 step 249 (Lane 1): datetime component functions.

isweekend, quarter, week, timeofday, ymd, hms and today were
entirely undefined in Taraz (exist = 0 for all seven,
coordinator-verified and re-verified before this step),
although year/month/day/hour/minute/second/weekday exist, so
the standard documented component extractions died at first
call.  This module implements the MathWorks contracts
(datetime.isweekend / .quarter / .week / .timeofday / .ymd /
.hms and today reference pages, R2026b):

- tf = isweekend(t): logical, same size, true on Saturday
  and Sunday (documented Fri 02-May-2014 .. Mon 05-May-2014
  -> [0 1 1 0]).  NaT is false.
- q = quarter(t): quarter numbers 1..4 (documented
  31-May/31-Aug/30-Nov-2013, 28-Feb/31-May-2014 ->
  [2 3 4 1 2]).  The legacy forms are kept: serial date
  numbers and text (quarter(738427.656845093) = 3,
  quarter("28-Sep-2021") = 3) and the fiscal month1
  (quarter of 28-Sep-2021 with month1 = 10 is 4); month1 is
  only for non-datetime input, as documented.
- w = week(t[,weekType]): 'weekofyear' (default; week 1
  starts on January 1st, every following week starts on a
  Sunday; documented five dates -> [22 35 48 9 22]),
  'weekofmonth' (same rule within the month),
  'iso-weekofyear' and 'iso-weekofmonth' (R2023a; ISO 8601
  Monday-start weeks, week 1 is the first week with at
  least four days in the year/month, extending across the
  boundary).  The page states ranges 1..53 and 1..5, but
  its own Sunday-start definition yields 54 for
  31-Dec-2000 (leap year starting on a Saturday) and 6 for
  30-Aug-2020; the definition is followed, not the stated
  range, and those two edges are locked in the guard as
  definition-derived, not as documented values.
- [T,D] = timeofday(DT): T the duration elapsed since
  midnight, D the date portion at midnight (D + T == DT
  for the unzoned datetimes Taraz stores; DST/zone forms
  do not exist here).  NaT gives a NaN duration and NaT.
- [y,m,d] = ymd(t): year/month/day numbers, same size,
  equivalent to year/month/day (documented y
  [2013 2013 2013 2014 2014], m [5 8 11 2 5],
  d [31 31 30 28 31]).  NaT gives NaN.
- [h,m,s] = hms(t): hour/minute/second numbers of a
  datetime or a duration, same size, s may be fractional.
  A duration's hours are not wrapped at 24 and a negative
  duration gives signed components.  NaT / NaN duration
  gives NaN.
- d = today: the current date as a serial date number;
  today("datenum") the same explicitly, today("datetime")
  a datetime at midnight.  (Not recommended by MathWorks;
  datetime("today") is the modern form and already works.)

Rejected by name, never approximated: non-datetime input
where the contract wants datetime (serial numbers for
week/isweekend/timeofday/ymd), quarter's datestr-format
third input F, month1 with a datetime input, unknown
weekType / outputType, calendarDuration for hms, and
non-finite durations for hms.

Witness: test_compat249.py -- 15 of 16 guard tests red
before (14 undefined-function errors and the exist check;
the rejection test passed vacuously), green after;
reference values are the MathWorks pages' own examples.
Builtins +7.
"""

import datetime as _datetime


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    DateTimeArray = H["DateTimeArray"]
    DurationArray = H["DurationArray"]
    datenum_of = H["datenum_of"]
    from_datenum = H["from_datenum"]
    CAT = "تاریخ و زمان"

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def need_datetime(name, a, extra=0):
        if len(a) != 1 + extra or \
                not isinstance(a[0], DateTimeArray):
            err(name, f"{name}(t)؛ t آرایهٔ datetime است")
        return a[0]

    def grid(dt, fn, dtype=float):
        """Elementwise map over a datetime grid, same size
        (empty grids keep their shape)."""
        rows = [[fn(x) for x in row] for row in dt.data]
        if not dt.size:
            return np.empty(dt.shape, dtype=dtype)
        return np.array(rows, dtype=dtype).reshape(dt.shape)

    def is_nat(x):
        return x != x

    def clock_parts(x):
        """(hour, minute, second) of a datenum, second
        fractional.  Taraz stores datenums as doubles, so
        the resolution near 7.4e5 days is ~10 microseconds;
        seconds are rounded to that grid, never coarser."""
        secs = round((x - np.floor(x)) * 86400.0, 5)
        if secs >= 86400.0:
            secs -= 86400.0
        h = int(secs // 3600)
        m = int((secs - 3600 * h) // 60)
        s = secs - 3600 * h - 60 * m
        if s >= 60.0:            # float dust at a boundary
            s -= 60.0
            m += 1
            if m == 60:
                m, h = 0, (h + 1) % 24
        return float(h), float(m), float(s)

    # ---------- isweekend ----------
    def isweekend(it, a):
        dt = need_datetime("isweekend", a)
        # Python Mon=0..Sun=6; weekend is Sat=5, Sun=6.
        return grid(dt, lambda x: False if is_nat(x) else
                    from_datenum(x).weekday() >= 5, dtype=bool)

    # ---------- quarter ----------
    _TEXT_FORMATS = ("%Y-%m-%d", "%d-%b-%Y", "%Y/%m/%d",
                     "%m/%d/%Y", "%Y-%m-%d %H:%M:%S",
                     "%d-%b-%Y %H:%M:%S")

    def parse_text_month(text):
        t = text.strip()
        for fmt in _TEXT_FORMATS:
            try:
                return _datetime.datetime.strptime(
                    t, fmt).month
            except ValueError:
                continue
        err("quarter", f"تاریخ متنی خوانده نشد: {text!r}؛ "
            "صورت 'yyyy-mm-dd' یا 'dd-MMM-yyyy' بده، یا "
            "datetime بساز")

    def quarter_of_month(month, month1):
        return float((month - month1) % 12 // 3 + 1)

    def quarter(it, a):
        if not a or len(a) > 3:
            err("quarter", "q = quarter(t) یا "
                "quarter(t, month1)؛ t datetime یا شمارهٔ "
                "سریالی یا متن تاریخ است")
        if len(a) == 3:
            err("quarter", "ورودی سوم F (قالب datestr) "
                "پشتیبانی نمی‌شود؛ تاریخ را با datetime "
                "بساز و quarter(t) صدا بزن")
        month1 = 1
        if len(a) == 2:
            if isinstance(a[0], DateTimeArray):
                err("quarter", "month1 فقط وقتی است که "
                    "ورودی نخست datetime نباشد")
            v = a[1]
            if type(v) is not np.ndarray or v.size != 1 or \
                    v.dtype.kind not in "iuf":
                err("quarter", "month1 عدد صحیح 1 تا 12 است")
            month1 = float(v.ravel()[0])
            if month1 != int(month1) or \
                    not 1 <= month1 <= 12:
                err("quarter", "month1 عدد صحیح 1 تا 12 است")
            month1 = int(month1)
        t = a[0]
        if isinstance(t, DateTimeArray):
            return grid(t, lambda x: np.nan if is_nat(x)
                        else quarter_of_month(
                            from_datenum(x).month, 1))
        text = text_of(t)
        if text is not None:
            return np.array([[quarter_of_month(
                parse_text_month(text), month1)]])
        if isinstance(t, (StringArray, CellArray)):
            rows = []
            for row in t.data:
                out = []
                for v in row:
                    s = text_of(v)
                    if s is None and v is None:
                        out.append(np.nan)
                    elif s is None:
                        err("quarter", "متن تاریخ می‌خواهد")
                    else:
                        out.append(quarter_of_month(
                            parse_text_month(s), month1))
                rows.append(out)
            if not t.size:
                return np.empty(t.shape)
            return np.array(rows, dtype=float).reshape(t.shape)
        if type(t) is np.ndarray and t.dtype.kind in "iuf":
            arr = t.reshape(t.shape if t.ndim == 2
                            else (1, t.size))
            rows = []
            for row in arr:
                out = []
                for x in row:
                    x = float(x)
                    if x != x:
                        out.append(np.nan)
                        continue
                    try:
                        month = from_datenum(x).month
                    except (ValueError, OverflowError):
                        err("quarter", "شمارهٔ سریالی "
                            f"{x:g} تاریخ معتبر نیست")
                    out.append(quarter_of_month(month,
                                                month1))
                rows.append(out)
            return np.array(rows, dtype=float).reshape(arr.shape)
        err("quarter", "t datetime یا شمارهٔ سریالی یا متن "
            "تاریخ است")

    # ---------- week ----------
    def sunday_start_week(day_index, first_day):
        """Week 1 starts on first_day (Jan 1 / the 1st),
        every following week starts on a Sunday."""
        # weekday() of the first day, Sunday = 0
        offset = (first_day.weekday() + 1) % 7
        return float((day_index - 1 + offset) // 7 + 1)

    def iso_weekofmonth(date):
        def anchor(y, m):
            fourth = _datetime.date(y, m, 4)
            return fourth - _datetime.timedelta(
                days=fourth.weekday())
        start = anchor(date.year, date.month)
        if date < start:
            # In the last ISO week of the previous month.
            y, m = ((date.year - 1, 12) if date.month == 1
                    else (date.year, date.month - 1))
            start = anchor(y, m)
            return float((date - start).days // 7 + 1)
        y, m = ((date.year + 1, 1) if date.month == 12
                else (date.year, date.month + 1))
        if date >= anchor(y, m):
            return 1.0     # week 1 of the next month
        return float((date - start).days // 7 + 1)

    def week_value(date, kind):
        if kind == "weekofyear":
            jan1 = _datetime.date(date.year, 1, 1)
            return sunday_start_week(
                (date - jan1).days + 1, jan1)
        if kind == "weekofmonth":
            first = _datetime.date(date.year, date.month, 1)
            return sunday_start_week(date.day, first)
        if kind == "iso-weekofyear":
            return float(date.isocalendar()[1])
        return iso_weekofmonth(date)

    def week(it, a):
        if not a or len(a) > 2 or \
                not isinstance(a[0], DateTimeArray):
            err("week", "w = week(t) یا week(t, weekType)؛ "
                "t آرایهٔ datetime است")
        kind = "weekofyear"
        if len(a) == 2:
            text = text_of(a[1])
            if text is None or text.strip().lower() not in (
                    "weekofyear", "weekofmonth",
                    "iso-weekofyear", "iso-weekofmonth"):
                err("week", "weekType یکی از 'weekofyear' و "
                    "'weekofmonth' و 'iso-weekofyear' و "
                    "'iso-weekofmonth' است")
            kind = text.strip().lower()
        dt = a[0]
        return grid(dt, lambda x: np.nan if is_nat(x) else
                    week_value(from_datenum(x).date(), kind))

    # ---------- timeofday ----------
    def timeofday(it, a):
        dt = need_datetime("timeofday", a)
        t_rows, d_rows = [], []
        for row in dt.data:
            t_row, d_row = [], []
            for x in row:
                if is_nat(x):
                    t_row.append(np.nan)
                    d_row.append(np.nan)
                else:
                    day = float(np.floor(x))
                    t_row.append(x - day)
                    d_row.append(day)
            t_rows.append(t_row)
            d_rows.append(d_row)
        ncols = dt.shape[1]
        return multi_out(it, [
            DurationArray(t_rows, "h", ncols=ncols,
                          fmt="hh:mm:ss"),
            DateTimeArray(d_rows, dt.fmt, ncols=ncols)])

    # ---------- ymd / hms ----------
    def ymd(it, a):
        dt = need_datetime("ymd", a)

        def part(idx):
            return grid(dt, lambda x: np.nan if is_nat(x)
                        else float((from_datenum(x).year,
                                    from_datenum(x).month,
                                    from_datenum(x).day)[idx]))
        return multi_out(it, [part(0), part(1), part(2)])

    def hms(it, a):
        if len(a) != 1 or not isinstance(
                a[0], (DateTimeArray, DurationArray)):
            err("hms", "[h,m,s] = hms(t)؛ t آرایهٔ "
                "datetime یا duration است")
        t = a[0]
        if isinstance(t, DateTimeArray):
            def parts(x):
                return (np.nan, np.nan, np.nan) if is_nat(x) \
                    else clock_parts(x)
        else:
            def parts(days):
                if days != days:
                    return (np.nan, np.nan, np.nan)
                if days in (np.inf, -np.inf):
                    err("hms", "duration نامتناهی مؤلفهٔ "
                        "ساعت و دقیقه و ثانیه ندارد")
                sign = -1.0 if days < 0 else 1.0
                secs = round(abs(days) * 86400.0, 5)
                h = int(secs // 3600)
                m = int((secs - 3600 * h) // 60)
                s = secs - 3600 * h - 60 * m
                return (sign * h, sign * m, sign * s)
        cols = [[], [], []]
        for row in t.data:
            split = [parts(x) for x in row]
            for i in range(3):
                cols[i].append([p[i] for p in split])
        outs = [np.array(c, dtype=float).reshape(t.shape)
                if t.size else np.empty(t.shape)
                for c in cols]
        return multi_out(it, outs)

    # ---------- today ----------
    def today(it, a):
        if len(a) > 1:
            err("today", "d = today یا today('datenum') یا "
                "today('datetime')")
        kind = "datenum"
        if a:
            text = text_of(a[0])
            if text is None or text.strip().lower() not in (
                    "datenum", "datetime"):
                err("today", "outputType یکی از 'datenum' و "
                    "'datetime' است")
            kind = text.strip().lower()
        now = _datetime.datetime.now()
        midnight = now.replace(hour=0, minute=0, second=0,
                               microsecond=0)
        num = datenum_of(midnight)
        if kind == "datetime":
            return DateTimeArray([[num]])
        return np.array([[float(num)]])

    return {
        "isweekend": (
            isweekend,
            "tf = isweekend(t)\n"
            "برای هر عنصر datetime ‏t می‌گوید آخر هفته است "
            "یا نه: شنبه و یکشنبه true و بقیه false؛ خروجی "
            "logical هم‌اندازهٔ t است و NaT، ‏false می‌دهد.\n"
            "مثال: tf = isweekend(datetime(2014, 5, 2:5))",
            (1, 1), CAT),
        "quarter": (
            quarter,
            "q = quarter(t)  یا  q = quarter(t, month1)\n"
            "شمارهٔ فصل هر عنصر t، از 1 تا 4. t می‌تواند "
            "datetime یا شمارهٔ سریالی یا متن تاریخ باشد؛ "
            "month1 (فقط برای ورودی غیر datetime) ماه نخست "
            "سال مالی است، چنان‌که فصل 28-Sep-2021 با "
            "month1=10 برابر 4 می‌شود. NaT، ‏NaN می‌دهد.\n"
            "مثال: q = quarter(datetime(2013, 5, 31))",
            (-2, 1), CAT),
        "week": (
            week,
            "w = week(t)  یا  w = week(t, weekType)\n"
            "شمارهٔ هفتهٔ هر عنصر datetime. پیش‌فرض "
            "'weekofyear' است: هفتهٔ 1 از یکم ژانویه آغاز "
            "می‌شود و هر هفتهٔ پس از آن از یکشنبه؛ "
            "'weekofmonth' همان قاعده در ماه است و "
            "'iso-weekofyear' و 'iso-weekofmonth' قاعدهٔ "
            "ISO 8601 (آغاز دوشنبه، هفتهٔ 1 نخستین هفتهٔ "
            "دست‌کم چهارروزه) است. NaT، ‏NaN می‌دهد.\n"
            "مثال: w = week(datetime(2013, 5, 31))",
            (-2, 1), CAT),
        "timeofday": (
            timeofday,
            "T = timeofday(DT)  یا  [T, D] = timeofday(DT)\n"
            "T مدت سپری‌شده از نیمه‌شب برای هر عنصر "
            "datetime به صورت duration است و D بخش تاریخ "
            "در نیمه‌شب؛ D + T همان DT است. NaT، ‏duration "
            "‏NaN و NaT می‌دهد.\n"
            "مثال: T = timeofday(datetime(2021, 9, 28, "
            "13, 30, 0))",
            (1, 2), CAT),
        "ymd": (
            ymd,
            "[y, m, d] = ymd(t)\n"
            "سال و ماه و روز هر عنصر datetime در سه آرایهٔ "
            "عددی جدا و هم‌اندازهٔ t؛ هم‌ارز year و month و "
            "day است. NaT، ‏NaN می‌دهد.\n"
            "مثال: [y, m, d] = ymd(datetime(2013, 5, 31))",
            (1, 3), CAT),
        "hms": (
            hms,
            "[h, m, s] = hms(t)\n"
            "ساعت و دقیقه و ثانیهٔ هر عنصر datetime یا "
            "duration در سه آرایهٔ عددی جدا و هم‌اندازهٔ t؛ "
            "ثانیه می‌تواند کسری باشد، ساعت duration از 24 "
            "نمی‌پیچد و duration منفی مؤلفه‌های هم‌علامت "
            "می‌دهد. NaT و duration ‏NaN، ‏NaN می‌دهد.\n"
            "مثال: [h, m, s] = hms(duration(1, 30, 15))",
            (1, 3), CAT),
        "today": (
            today,
            "d = today  یا  d = today('datetime')\n"
            "تاریخ امروز: پیش‌فرض شمارهٔ سریالی تاریخ است، "
            "با 'datenum' همان صریح و با 'datetime' مقدار "
            "datetime در نیمه‌شب. صورت نوینش "
            "datetime('today') است.\n"
            "مثال: d = today",
            (0, 1), CAT),
    }
