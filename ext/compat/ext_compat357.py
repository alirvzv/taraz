"""Plan-2 step 357 (Lane 1): datetime family defects D1-D8 of
fuzz354-fa.md (642 of 3870 elements), checked claim by claim
against the documented MathWorks contract.  Three catalogue
claims did not survive that check and are rejected, not
implemented:

- D5 eomdate(StartDate,Months) is Excel EOMONTH, not MATLAB.
  The MathWorks eomdate page documents eomdate(Date) and
  eomdate(Year,Month,outputType) (example eomdate(2001,2) =
  730910), so that contract is implemented instead and the
  fuzz354 eomdate sections (60 elements) stay mismatched.
- D6 split(duration,...) is not documented: the Dates and
  Time page lists split as "Split calendar duration into
  numeric and duration units" only (duration components are
  hms).  split(calendarDuration,...) is implemented;
  split(duration,...) is a named error (3 fuzz elements).
- D3 datestr codes 14/16: the datestr page's table gives
  '3:45:17 PM' and states HH has no leading zeros when AM/PM
  is used, so the hour is not zero-padded as the fuzz354
  strftime reference assumed (2 elements).
- D7 numeric dow: the fuzz354 reference reads dow 2 as
  Tuesday (Python weekday index 1); documented MATLAB dow
  is 1=Sunday .. 7=Saturday, so 2 is Monday (3 elements).

Implemented: D1 datenum/datevec arrays, m-by-3/6 matrices and
rollover (month < 1 set to 1, documented); D2 datetime
ConvertFrom (posixtime/excel/excel1904/juliandate/
modifiedjuliandate/yyyymmdd/datenum), InputFormat and
TimeZone (wall time stored, zone attached; posixtime,
juliandate, isdst and tzoffset honour it); D3 datestr codes
-1..31 with AM/PM; D4 month/day 'name'/'shortname' (day also
'dayofweek'/'dayofyear'), fractional second and
'secondofday', weekday on serials/text; D6 duration
'Format'/'InputFormat' and split(calendarDuration);
D7 dateshift 'dayofweek' text rules next/previous/nearest
(next = on or after, previous = on or before, at midnight;
the no-rule default is 'next', so the step-201 pin that
expected the previous Sunday was updated); D8
juliandate(t,'modifiedjuliandate').

Honest remainders: the TimeZone/Format values ride on
subclass instances, so mr.py property access (t.TimeZone,
d.Format for colon formats, t.Second rounding) and some
core operations that rebuild a plain DateTimeArray do not
see them; ambiguous/nonexistent wall times use the
zoneinfo fold=0 reading; excel serial 60 (the fake
29-Feb-1900) maps to 1-Mar-1900; weekday's second output
keeps the house full-name default (documented default is
the short name; 'short'/'long' are honoured when given).

Invalid input raises EvalError, never a raw Python error.
No new builtin names.
"""
import calendar
import datetime as _dt
import math
import re


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    DateTimeArray = H["DateTimeArray"]
    DurationArray = H["DurationArray"]
    CalDur = H["CalendarDurationArray"]
    StringArray = H["StringArray"]
    CellArray = H["CellArray"]

    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title
    CAT = "تاریخ و زمان"

    MONTHS = ("January", "February", "March", "April", "May",
              "June", "July", "August", "September", "October",
              "November", "December")
    DOWS = ("Sunday", "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday")

    class ZonedDateTime(DateTimeArray):
        tz = None

        def _spawn(self, rows):
            out = ZonedDateTime(rows, self.fmt,
                                ncols=len(rows[0]) if rows
                                else self.shape[1])
            out.tz = self.tz
            return out

    class FormattedDuration(DurationArray):
        fmt = None

        def _spawn(self, rows):
            out = FormattedDuration(
                rows, self.unit,
                ncols=len(rows[0]) if rows else self.shape[1])
            out.fmt = self.fmt
            return out

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # -------------------------------------------------- civil math
    def days_from_civil(y, m, d):
        y -= 1 if m <= 2 else 0
        era = y // 400
        yoe = y - era * 400
        mp = m - 3 if m > 2 else m + 9
        doy = (153 * mp + 2) // 5 + d - 1
        doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
        return era * 146097 + doe - 719468

    def civil_from_days(z):
        z += 719468
        era = z // 146097
        doe = z - era * 146097
        yoe = (doe - doe // 1460 + doe // 36524
               - doe // 146096) // 365
        y = yoe + era * 400
        doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
        mp = (5 * doy + 2) // 153
        d = doy - (153 * mp + 2) // 5 + 1
        m = mp + 3 if mp < 10 else mp - 9
        return y + (1 if m <= 2 else 0), m, d

    def serial_ymd(y, m, d):
        return float(days_from_civil(y, m, d) + 719529)

    def month_last(y, m):
        if m == 12:
            return 31
        return int(serial_ymd(y, m + 1, 1)
                   - serial_ymd(y, m, 1))

    def from_serial(x):
        """(y, m, d, H, MI, S float) or None for NaN."""
        if x != x:
            return None
        day = math.floor(x)
        secs = round((x - day) * 86400e5) / 1e5
        if secs >= 86400:
            day += 1
            secs -= 86400
        y, m, d = civil_from_days(day - 719529)
        hh = int(secs // 3600)
        mi = int((secs - hh * 3600) // 60)
        ss = round(secs - hh * 3600 - mi * 60, 5)
        return y, m, d, hh, mi, ss

    def components_serial(name, y, m, d, hh=0, mi=0, ss=0.0):
        """datenum rollover: month < 1 -> 1, other fields carry."""
        for v, what in ((y, "Year"), (m, "Month"), (d, "Day"),
                        (hh, "Hour"), (mi, "Minute")):
            if v != int(v):
                err(name, f"{what} عدد صحیح است (فقط ثانیه کسری "
                    "می‌شود)")
        y, m, d, hh, mi = int(y), int(m), int(d), int(hh), int(mi)
        if m < 1:
            m = 1
        y += (m - 1) // 12
        m = (m - 1) % 12 + 1
        return serial_ymd(y, m, 1) + (d - 1) \
            + (hh * 3600 + mi * 60 + ss) / 86400

    # ---------------------------------------------------- helpers
    def num_grid(name, v, what="X"):
        if text_of(v) is not None or isinstance(
                v, (DateTimeArray, DurationArray, CalDur,
                    StringArray, CellArray)):
            err(name, f"{what} عددی است")
        try:
            a = np.asarray(H["as_array"](v))
        except Exception:
            err(name, f"{what} عددی است")
        if a.dtype == object or np.iscomplexobj(a) or a.ndim > 2:
            err(name, f"{what} عدد حقیقی دوبعدی است")
        if a.ndim == 0:
            a = a.reshape(1, 1)
        elif a.ndim == 1:
            a = a.reshape(1, -1)
        return np.asarray(a, dtype=float)

    def broadcast(name, grids):
        try:
            return np.broadcast_arrays(*grids)
        except ValueError:
            err(name, "ابعاد ورودی‌ها با هم نمی‌خواند")

    def text_grid(v):
        return _mr._text_items(v)

    def serial_grid(name, v, what="D"):
        """(shape, flat column-major serials) from datetime,
        numeric or text input; None if not one of those."""
        if isinstance(v, DateTimeArray):
            return v.shape, [float(x)
                             for x in v.flat_column_major()]
        items = text_grid(v)
        if items is not None:
            shape, texts = items
            vals = []
            for t in texts:
                if t is None:
                    vals.append(np.nan)
                else:
                    vals.append(parse_text_serial(name, t))
            return shape, vals
        try:
            a = num_grid(name, v, what)
        except EvalError:
            return None
        return a.shape, [float(x) for x in a.ravel(order="F")]

    def rows_of(shape, flat):
        r, c = shape
        return [[flat[j * r + i] for j in range(c)]
                for i in range(r)]

    def grid_array(shape, flat):
        if shape[0] == 0 or shape[1] == 0:
            return np.empty(shape, dtype=float)
        return np.array(rows_of(shape, flat), dtype=float)

    # ------------------------------------------------ text parsing
    _TEXT_FMTS = (
        "%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M", "%Y-%m-%d", "%Y/%m/%d %H:%M:%S",
        "%Y/%m/%d", "%d-%b-%Y %H:%M:%S", "%d-%b-%Y %H:%M",
        "%d-%b-%Y", "%d-%B-%Y", "%b %d, %Y", "%B %d, %Y",
        "%m/%d/%Y %H:%M:%S", "%m/%d/%Y", "%d/%m/%Y",
        "%m/%d/%y", "%d-%b-%y", "%Y%m%dT%H%M%S",
        "%Y-%m-%dT%H:%M:%S", "%H:%M:%S.%f", "%H:%M:%S",
        "%H:%M", "%I:%M:%S %p", "%I:%M %p")

    def parse_text_serial(name, text, fmt=None, pivot=None):
        text = text.strip()
        if fmt is not None:
            return parse_legacy_format(name, text, fmt, pivot)
        low = text.lower()
        now = _dt.datetime.now()
        if low in ("now", "today", "yesterday", "tomorrow"):
            base = now if low == "now" else now.replace(
                hour=0, minute=0, second=0, microsecond=0)
            if low == "yesterday":
                base -= _dt.timedelta(days=1)
            elif low == "tomorrow":
                base += _dt.timedelta(days=1)
            return serial_ymd(base.year, base.month, base.day) \
                + (base.hour * 3600 + base.minute * 60
                   + base.second + base.microsecond / 1e6) / 86400
        for f in _TEXT_FMTS:
            try:
                w = _dt.datetime.strptime(text, f)
            except ValueError:
                continue
            if f.startswith(("%H", "%I")):
                w = w.replace(year=now.year, month=1, day=1)
            return serial_ymd(w.year, w.month, w.day) \
                + (w.hour * 3600 + w.minute * 60 + w.second
                   + w.microsecond / 1e6) / 86400
        err(name, f"تاریخ خوانده نشد: {text!r}")

    _LEGACY_CODES = {
        -1: None, 0: "dd-mmm-yyyy HH:MM:SS", 1: "dd-mmm-yyyy",
        2: "mm/dd/yy", 3: "mmm", 4: "m", 5: "mm", 6: "mm/dd",
        7: "dd", 8: "ddd", 9: "d", 10: "yyyy", 11: "yy",
        12: "mmmyy", 13: "HH:MM:SS", 14: "HH:MM:SS PM",
        15: "HH:MM", 16: "HH:MM PM", 17: "QQ-yy", 18: "QQ",
        19: "dd/mm", 20: "dd/mm/yy",
        21: "mmm.dd,yyyy HH:MM:SS", 22: "mmm.dd,yyyy",
        23: "mm/dd/yyyy", 24: "dd/mm/yyyy", 25: "yy/mm/dd",
        26: "yyyy/mm/dd", 27: "QQ-yyyy", 28: "mmmyyyy",
        29: "yyyy-mm-dd", 30: "yyyymmddTHHMMSS",
        31: "yyyy-mm-dd HH:MM:SS"}

    def legacy_fmt(name, fmt):
        """Format string from a numeric code or text format."""
        t = text_of(fmt)
        if t is not None:
            return t
        a = num_grid(name, fmt, "format")
        if a.size != 1 or float(a.ravel()[0]) \
                != int(float(a.ravel()[0])):
            err(name, "شمارهٔ قالب عدد صحیح -1 تا 31 است")
        code = int(float(a.ravel()[0]))
        if code not in _LEGACY_CODES:
            err(name, "شمارهٔ قالب شناخته‌شده نیست (-1 تا 31)")
        return _LEGACY_CODES[code]

    _LEGACY_TOKENS = ("yyyy", "mmmm", "dddd", "mmm", "ddd",
                      "yy", "QQ", "mm", "dd", "HH", "MM", "SS",
                      "FFF", "AM", "PM", "m", "d")

    def format_legacy(serial, fmt):
        parts = from_serial(serial)
        if parts is None:
            err("datestr", "NaT قالب‌بندی نمی‌شود")
        y, mo, d, hh, mi, ss = parts
        ampm = "AM" if hh < 12 else "PM"
        has_ampm = "AM" in fmt or "PM" in fmt
        h12 = hh % 12 or 12
        vals = {
            "yyyy": f"{y:04d}", "yy": f"{y % 100:02d}",
            "QQ": f"Q{(mo - 1) // 3 + 1}",
            "mmmm": MONTHS[mo - 1], "mmm": MONTHS[mo - 1][:3],
            "mm": f"{mo:02d}", "m": MONTHS[mo - 1][0],
            "dddd": DOWS[int(serial) % 7] if False else
            DOWS[(civil_weekday(y, mo, d))],
            "ddd": DOWS[civil_weekday(y, mo, d)][:3],
            "dd": f"{d:02d}", "d": DOWS[civil_weekday(y, mo, d)][0],
            "HH": str(h12) if has_ampm else f"{hh:02d}",
            "MM": f"{mi:02d}", "SS": f"{int(ss):02d}",
            "FFF": f"{int(round((ss - int(ss)) * 1000)):03d}",
            "AM": ampm, "PM": ampm}
        out, i = [], 0
        while i < len(fmt):
            for tok in _LEGACY_TOKENS:
                if fmt.startswith(tok, i):
                    out.append(vals[tok])
                    i += len(tok)
                    break
            else:
                out.append(fmt[i])
                i += 1
        return "".join(out)

    def civil_weekday(y, m, d):
        """0=Sunday .. 6=Saturday."""
        return (days_from_civil(y, m, d) + 4) % 7

    def parse_legacy_format(name, text, fmt, pivot=None):
        fmt = legacy_fmt(name, fmt)
        if fmt is None:
            return parse_text_serial(name, text)
        pat, fields, i = [], [], 0
        rx = {"yyyy": r"(\d{4})", "yy": r"(\d{2})",
              "QQ": r"Q([1-4])", "mmmm": r"([A-Za-z]+)",
              "mmm": r"([A-Za-z]{3,9})", "mm": r"(\d{1,2})",
              "dddd": r"([A-Za-z]+)", "ddd": r"([A-Za-z]{3,9})",
              "dd": r"(\d{1,2})", "HH": r"(\d{1,2})",
              "MM": r"(\d{1,2})", "SS": r"(\d{1,2})",
              "FFF": r"(\d{1,9})", "AM": r"(AM|PM|am|pm)",
              "PM": r"(AM|PM|am|pm)"}
        while i < len(fmt):
            for tok in _LEGACY_TOKENS:
                if fmt.startswith(tok, i):
                    if tok in ("m", "d"):
                        err(name, f"نشانهٔ '{tok}' در قالب ورودی "
                            "یکتا خوانده نمی‌شود")
                    pat.append(rx[tok])
                    fields.append(tok)
                    i += len(tok)
                    break
            else:
                pat.append(re.escape(fmt[i]))
                i += 1
        m = re.fullmatch("".join(pat), text.strip())
        if not m:
            err(name, f"تاریخ {text!r} با قالب {fmt!r} نمی‌خواند")
        got = dict(zip(fields, m.groups()))
        now = _dt.datetime.now()
        year = now.year
        if "yyyy" in got:
            year = int(got["yyyy"])
        elif "yy" in got:
            p = pivot if pivot is not None else now.year - 50
            year = p + (int(got["yy"]) - p) % 100
        month = 1
        if "mm" in got:
            month = int(got["mm"])
        elif "mmm" in got or "mmmm" in got:
            word = (got.get("mmmm") or got["mmm"]).lower()
            hit = [k + 1 for k, mn in enumerate(MONTHS)
                   if mn.lower().startswith(word)]
            if len(hit) != 1:
                err(name, f"نام ماه خوانده نشد: {word!r}")
            month = hit[0]
        elif "QQ" in got:
            month = (int(got["QQ"]) - 1) * 3 + 1
        day = int(got.get("dd", 1))
        hh = int(got.get("HH", 0))
        if "AM" in got or "PM" in got:
            ap = (got.get("AM") or got.get("PM")).upper()
            hh = hh % 12 + (12 if ap == "PM" else 0)
        mi = int(got.get("MM", 0))
        ss = float(got.get("SS", 0))
        if "FFF" in got:
            ss += float("0." + got["FFF"])
        if not 1 <= month <= 12 or not 1 <= day \
                <= month_last(year, month):
            err(name, f"تاریخ نامعتبر است: {text!r}")
        return serial_ymd(year, month, day) \
            + (hh * 3600 + mi * 60 + ss) / 86400

    def parse_input_format(name, text, fmt, pivot=None):
        """datetime InputFormat (yyyy-MM-dd HH:mm:ss.SSS a)."""
        tokens = ("yyyy", "MMMM", "EEEE", "MMM", "EEE", "SSS",
                  "yy", "MM", "dd", "HH", "hh", "mm", "ss",
                  "DDD", "M", "d", "H", "h", "m", "s", "a")
        rx = {"yyyy": r"(\d{4})", "yy": r"(\d{2})",
              "MMMM": r"([A-Za-z]+)", "MMM": r"([A-Za-z]{3,9})",
              "MM": r"(\d{1,2})", "M": r"(\d{1,2})",
              "dd": r"(\d{1,2})", "d": r"(\d{1,2})",
              "HH": r"(\d{1,2})", "H": r"(\d{1,2})",
              "hh": r"(\d{1,2})", "h": r"(\d{1,2})",
              "mm": r"(\d{1,2})", "m": r"(\d{1,2})",
              "ss": r"(\d{1,2})", "s": r"(\d{1,2})",
              "SSS": r"(\d{1,9})", "DDD": r"(\d{1,3})",
              "EEEE": r"([A-Za-z]+)", "EEE": r"([A-Za-z]{3,9})",
              "a": r"(AM|PM|am|pm)"}
        pat, fields, i = [], [], 0
        while i < len(fmt):
            if fmt[i] == "'":
                j = fmt.find("'", i + 1)
                if j < 0:
                    err(name, "InputFormat: نقل‌قول بسته نشده است")
                pat.append(re.escape(fmt[i + 1:j]))
                i = j + 1
                continue
            for tok in tokens:
                if fmt.startswith(tok, i):
                    pat.append(rx[tok])
                    fields.append(tok)
                    i += len(tok)
                    break
            else:
                if fmt[i].isalpha():
                    err(name, f"InputFormat: نشانهٔ '{fmt[i]}' "
                        "پشتیبانی نمی‌شود")
                pat.append(re.escape(fmt[i]))
                i += 1
        m = re.fullmatch("".join(pat), text.strip())
        if not m:
            err(name, f"تاریخ {text!r} با InputFormat "
                f"{fmt!r} نمی‌خواند")
        got = {}
        for tok, val in zip(fields, m.groups()):
            got.setdefault(tok, val)
        now = _dt.datetime.now()
        has_date = any(k in got for k in
                       ("yyyy", "yy", "MM", "M", "MMM", "MMMM",
                        "dd", "d", "DDD"))
        year = now.year
        if "yyyy" in got:
            year = int(got["yyyy"])
        elif "yy" in got:
            yy = int(got["yy"])
            if pivot is not None:
                year = pivot + (yy - pivot) % 100
            else:
                year = 2000 + yy if yy <= 68 else 1900 + yy
        month = now.month if not has_date else 1
        if "MM" in got or "M" in got:
            month = int(got.get("MM") or got["M"])
        elif "MMM" in got or "MMMM" in got:
            word = (got.get("MMMM") or got["MMM"]).lower()
            hit = [k + 1 for k, mn in enumerate(MONTHS)
                   if mn.lower().startswith(word)]
            if len(hit) != 1:
                err(name, f"نام ماه خوانده نشد: {word!r}")
            month = hit[0]
        day = int(got.get("dd") or got.get("d")
                  or (now.day if not has_date else 1))
        if "DDD" in got:
            base = serial_ymd(year, 1, 1) + int(got["DDD"]) - 1
            y2, month, day = from_serial(base)[:3]
            year = y2
        hh = int(got.get("HH") or got.get("H")
                 or got.get("hh") or got.get("h") or 0)
        if "a" in got:
            hh = hh % 12 + (12 if got["a"].upper() == "PM"
                            else 0)
        mi = int(got.get("mm") or got.get("m") or 0)
        ss = float(got.get("ss") or got.get("s") or 0)
        if "SSS" in got:
            ss += float("0." + got["SSS"])
        if not 1 <= month <= 12 or not 1 <= day \
                <= month_last(year, month) \
                or not 0 <= hh <= 23 or not 0 <= mi <= 59 \
                or not 0 <= ss < 61:
            err(name, f"تاریخ نامعتبر است: {text!r}")
        return serial_ymd(year, month, day) \
            + (hh * 3600 + mi * 60 + ss) / 86400

    # -------------------------------------------------- time zones
    def zone_of(name, zone):
        """(kind, value): kind fixed seconds / named ZoneInfo /
        local / None for unzoned."""
        if zone is None:
            return None
        z = zone.strip()
        if z == "":
            return None
        if z.upper() in ("UTC", "GMT", "Z"):
            return ("fixed", 0)
        m = re.fullmatch(r"([+-])(\d{1,2})(?::?(\d{2}))?", z)
        if m:
            secs = int(m.group(2)) * 3600 \
                + int(m.group(3) or 0) * 60
            if secs > 14 * 3600:
                err(name, f"TimeZone '{zone}' معتبر نیست")
            return ("fixed", secs if m.group(1) == "+" else -secs)
        if z.lower() == "local":
            return ("local", None)
        try:
            from zoneinfo import ZoneInfo
            return ("named", ZoneInfo(z))
        except Exception:
            err(name, f"TimeZone '{zone}' شناخته نیست؛ نام "
                "IANA مثل 'America/New_York' یا 'UTC' یا "
                "'+03:30' بده")

    def wall_offset(zone, serial):
        """(utc offset seconds, dst seconds) at a wall time."""
        kind, val = zone
        if kind == "fixed":
            return val, 0
        y, mo, d, hh, mi, ss = from_serial(serial)
        naive = _dt.datetime(y, mo, d, hh, mi, int(ss))
        if kind == "local":
            aware = naive.astimezone()
        else:
            aware = naive.replace(tzinfo=val)
        off = aware.utcoffset() or _dt.timedelta(0)
        dst = aware.dst() or _dt.timedelta(0)
        return off.total_seconds(), dst.total_seconds()

    def utc_offset(zone, utc_serial):
        kind, val = zone
        if kind == "fixed":
            return val, 0
        y, mo, d, hh, mi, ss = from_serial(utc_serial)
        aware = _dt.datetime(y, mo, d, hh, mi, int(ss),
                             tzinfo=_dt.timezone.utc)
        local = aware.astimezone() if kind == "local" \
            else aware.astimezone(val)
        off = local.utcoffset() or _dt.timedelta(0)
        dst = local.dst() or _dt.timedelta(0)
        return off.total_seconds(), dst.total_seconds()

    def tz_of(v):
        return getattr(v, "tz", None)

    def make_datetime(rows, fmt=None, tz=None, ncols=None):
        if tz is None:
            return DateTimeArray(rows, fmt, ncols=ncols)
        out = ZonedDateTime(rows, fmt, ncols=ncols)
        out.tz = tz
        return out

    def retime_zone(name, dt, zone):
        """datetime(dt,'TimeZone',zone): unzoned wall times are
        read in the new zone; zoned instants convert."""
        old = tz_of(dt)
        if old is None or zone is None:
            rows = [list(r) for r in dt.data]
        else:
            rows = []
            for row in dt.data:
                out = []
                for x in row:
                    if x != x:
                        out.append(np.nan)
                        continue
                    off_old, _ = wall_offset(old, x)
                    utc = x - off_old / 86400
                    off_new, _ = utc_offset(zone, utc)
                    out.append(utc + off_new / 86400)
                rows.append(out)
        return make_datetime(rows, dt.fmt, zone,
                             ncols=dt.shape[1])

    # ------------------------------------------------------- D1
    def datenum(it, a):
        name = "datenum"
        if not a:
            err(name, "datenum(Y,M,D) یا datenum(DateVector) یا "
                "datenum(DateString)")
        if len(a) == 1:
            v = a[0]
            if isinstance(v, (DateTimeArray, DurationArray)):
                return grid_array(
                    v.shape,
                    [float(x) for x in v.flat_column_major()])
            items = text_grid(v)
            if items is not None:
                shape, texts = items
                vals = [np.nan if t is None else
                        parse_text_serial(name, t) for t in texts]
                return np.array(vals, dtype=float).reshape(-1, 1)
            g = num_grid(name, v, "DateVector")
            if g.size == 0:
                return np.empty((0, 1))
            if g.shape[1] in (3, 6):
                rows = []
                for row in g:
                    vals = list(row) + [0, 0, 0]
                    if any(x != x for x in vals[:6]):
                        rows.append([np.nan])
                    elif not all(math.isfinite(x)
                                 for x in vals[:6]):
                        err(name, "مؤلفه‌ها متناهی‌اند")
                    else:
                        rows.append([components_serial(
                            name, *vals[:6])])
                return np.array(rows, dtype=float)
            if g.size == 1:
                # house form: a lone serial passes through
                return g.copy()
            err(name, "ورودی عددی تنها ماتریس m در 3 یا m در 6 "
                "(DateVector) است")
        if text_grid(a[0]) is not None:
            if len(a) > 3:
                err(name, "datenum(DateString,formatIn,PivotYear)")
            fmt = a[1]
            pivot = None
            if len(a) == 3:
                pg = num_grid(name, a[2], "PivotYear")
                if pg.size != 1:
                    err(name, "PivotYear اسکالر است")
                pivot = int(float(pg.ravel()[0]))
            shape, texts = text_grid(a[0])
            vals = [np.nan if t is None else
                    parse_text_serial(name, t, fmt, pivot)
                    for t in texts]
            return np.array(vals, dtype=float).reshape(-1, 1)
        if not 3 <= len(a) <= 6:
            err(name, "datenum(Y,M,D[,H,MN,S])")
        grids = broadcast(name, [num_grid(name, v, "مؤلفه")
                                 for v in a])
        shape = grids[0].shape
        out = np.empty(shape, dtype=float)
        for idx in np.ndindex(shape):
            vals = [float(g[idx]) for g in grids] + [0, 0, 0]
            if any(x != x for x in vals[:6]):
                out[idx] = np.nan
            elif not all(math.isfinite(x) for x in vals[:6]):
                err(name, "مؤلفه‌ها متناهی‌اند")
            else:
                out[idx] = components_serial(name, *vals[:6])
        return out

    def datevec(it, a):
        name = "datevec"
        if not 1 <= len(a) <= 3:
            err(name, "datevec(DateNumber) یا "
                "datevec(DateString,formatIn,PivotYear)")
        if text_grid(a[0]) is not None and len(a) > 1:
            pivot = None
            if len(a) == 3:
                pg = num_grid(name, a[2], "PivotYear")
                pivot = int(float(pg.ravel()[0]))
            shape, texts = text_grid(a[0])
            serials = [np.nan if t is None else
                       parse_text_serial(name, t, a[1], pivot)
                       for t in texts]
        else:
            if len(a) > 1:
                err(name, "قالب فقط برای ورودی متنی است")
            got = serial_grid(name, a[0], "DateNumber")
            if got is None:
                err(name, "datevec سریال یا datetime یا متن "
                    "می‌خواهد")
            shape, serials = got
        rows = []
        for x in serials:
            if x != x:
                rows.append([np.nan] * 6)
            elif not math.isfinite(x):
                err(name, "سریال متناهی است")
            else:
                rows.append(list(from_serial(x)))
        mat = np.array(rows, dtype=float).reshape(-1, 6) \
            if rows else np.empty((0, 6))
        if it._nout_stack[-1] > 1:
            return multi_out(it, [mat[:, k:k + 1]
                                  for k in range(6)])
        return mat

    # ------------------------------------------------------- D3
    def datestr(it, a):
        name = "datestr"
        if not a:
            err(name, "datestr(DateNumber[,formatOut])")
        args = list(a)
        if len(args) > 1 and text_of(args[-1]) is not None \
                and text_of(args[-1]).strip().lower() == "local":
            args = args[:-1]      # English only; see docstring
        if len(args) > 3:
            err(name, "datestr(D,formatOut,PivotYear)")
        fmt = legacy_fmt(name, args[1]) if len(args) > 1 else None
        pivot = None
        if len(args) == 3:
            pg = num_grid(name, args[2], "PivotYear")
            pivot = int(float(pg.ravel()[0]))
        v = args[0]
        if isinstance(v, DateTimeArray):
            serials = [float(x) for x in v.flat_column_major()]
            single = v.size == 1
        elif text_grid(v) is not None:
            shape, texts = text_grid(v)
            serials = [np.nan if t is None else
                       parse_text_serial(name, t) for t in texts]
            single = len(serials) == 1
        else:
            g = num_grid(name, v, "DateNumber")
            if g.shape[1] == 6 and g.size > 1 or \
                    g.shape == (1, 6):
                serials = []
                for row in g:
                    if any(x != x for x in row):
                        serials.append(np.nan)
                    else:
                        serials.append(components_serial(
                            name, *row))
                single = len(serials) == 1
            else:
                serials = [float(x)
                           for x in g.ravel(order="F")]
                single = g.size == 1
        texts = []
        for x in serials:
            if x != x or not math.isfinite(x):
                err(name, "NaT یا سریال نامتناهی قالب‌بندی "
                    "نمی‌شود")
            if fmt is None:
                # house default keeps the time (test_mr pin)
                texts.append(format_legacy(
                    x, "dd-mmm-yyyy HH:MM:SS"))
            else:
                texts.append(format_legacy(x, fmt))
        if single:
            return texts[0]
        # step 1061 (fuzz1057 D5): a vector datestr is a char
        # matrix, one row per date, not a cellstr column
        return _mr.CharArray(texts)

    # ------------------------------------------------------- D2
    def datetime_fn(it, a):
        name = "datetime"
        opts = {}
        args = []
        i = 0
        keys = ("format", "convertfrom", "inputformat",
                "timezone", "locale", "pivotyear")
        while i < len(a):
            key = text_of(a[i])
            if key is not None and key.strip().lower() in keys \
                    and len(args) >= 0 and i + 1 < len(a) \
                    and not (len(args) == 0 and i == 0):
                canon = key.strip().lower()
                if canon in opts:
                    err(name, f"گزینهٔ '{key}' دوبار آمده است")
                opts[canon] = a[i + 1]
                i += 2
            else:
                args.append(a[i])
                i += 1
        fmt = None
        if "format" in opts:
            fmt = text_of(opts["format"])
            if fmt is None:
                err(name, "Format رشته است")
        zone = None
        if "timezone" in opts:
            zt = text_of(opts["timezone"])
            if zt is None:
                err(name, "TimeZone رشته است")
            zone = zone_of(name, zt)
        if "locale" in opts:
            loc = text_of(opts["locale"])
            if loc is None or loc.strip().lower() not in (
                    "en_us", "en_gb", "system"):
                err(name, "Locale فقط 'en_US' پشتیبانی می‌شود")
        pivot = None
        if "pivotyear" in opts:
            pg = num_grid(name, opts["pivotyear"], "PivotYear")
            if pg.size != 1:
                err(name, "PivotYear اسکالر است")
            pivot = int(float(pg.ravel()[0]))

        if "convertfrom" in opts:
            kind = (text_of(opts["convertfrom"]) or "") \
                .strip().lower()
            if kind in ("epochtime", "ntp", ".net", "ntfs",
                        "tt2000"):
                err(name, f"ConvertFrom ‏'{kind}' خروجی "
                    "uint64/int64 می‌خواهد و عددهای تراز double "
                    "است؛ صورت‌های double: 'datenum' و "
                    "'posixtime' و 'excel' و 'excel1904' و "
                    "'juliandate' و 'modifiedjuliandate' و "
                    "'yyyymmdd'")
            if kind not in ("datenum", "posixtime", "excel",
                            "excel1904", "juliandate",
                            "modifiedjuliandate", "yyyymmdd"):
                err(name, "ConvertFrom یکی از 'datenum' و "
                    "'posixtime' و 'excel' و 'excel1904' و "
                    "'juliandate' و 'modifiedjuliandate' و "
                    "'yyyymmdd' است")
            if len(args) != 1:
                err(name, "ConvertFrom یک آرایهٔ عددی می‌خواهد")
            g = num_grid(name, args[0], "X")
            out = np.empty(g.shape, dtype=float)
            for idx in np.ndindex(g.shape):
                x = float(g[idx])
                if x != x:
                    out[idx] = np.nan
                elif not math.isfinite(x):
                    err(name, "X متناهی است")
                elif kind == "datenum":
                    out[idx] = x
                elif kind == "posixtime":
                    out[idx] = 719529 + x / 86400
                elif kind == "excel":
                    out[idx] = x + (693960 if x >= 61
                                    else 693961)
                elif kind == "excel1904":
                    out[idx] = x + 695422
                elif kind == "juliandate":
                    out[idx] = x - 1721058.5
                elif kind == "modifiedjuliandate":
                    out[idx] = x + 678942
                else:                    # yyyymmdd
                    if x != int(x) or x <= 0:
                        err(name, "yyyymmdd عدد YYYYMMDD است")
                    y, mo, d = int(x) // 10000, \
                        int(x) // 100 % 100, int(x) % 100
                    if not 1 <= mo <= 12 or not 1 <= d \
                            <= month_last(y, mo):
                        err(name, f"yyyymmdd نامعتبر است: {x:g}")
                    out[idx] = serial_ymd(y, mo, d)
            if kind == "posixtime":
                z = zone if zone is not None \
                    else ("fixed", 0)
                if zone is not None:
                    for idx in np.ndindex(out.shape):
                        if out[idx] == out[idx]:
                            off, _ = utc_offset(zone, out[idx])
                            out[idx] += off / 86400
                return make_datetime(out.tolist(), fmt, z,
                                     ncols=g.shape[1])
            return make_datetime(out.tolist(), fmt, zone,
                                 ncols=g.shape[1])

        if "inputformat" in opts:
            ifmt = text_of(opts["inputformat"])
            if ifmt is None or len(args) != 1 \
                    or text_grid(args[0]) is None:
                err(name, "InputFormat با متن تاریخ می‌آید: "
                    "datetime('31-Jan-2023','InputFormat',"
                    "'dd-MMM-yyyy')")
            shape, texts = text_grid(args[0])
            vals = [np.nan if t is None else
                    parse_input_format(name, t, ifmt, pivot)
                    for t in texts]
            return make_datetime(rows_of(shape, vals), fmt, zone,
                                 ncols=shape[1])

        # fractional seconds / 7th component need our builder;
        # everything else delegates to the previous builtin.
        frac = False
        if 3 <= len(args) <= 7 and all(
                text_of(v) is None for v in args):
            try:
                grids = [num_grid(name, v, "مؤلفه") for v in args]
                frac = len(args) == 7 or (
                    len(args) == 6 and np.any(
                        grids[5] != np.round(grids[5])))
            except EvalError:
                frac = False
        if frac:
            if any(g.size == 0 for g in grids):
                err(name, "مؤلفهٔ خالی با ثانیهٔ کسری نمی‌شود")
            grids = broadcast(name, grids)
            shape = grids[0].shape
            rows = []
            for i in range(shape[0]):
                row = []
                for j in range(shape[1]):
                    vals = [float(g[i, j]) for g in grids] \
                        + [0, 0, 0, 0]
                    y, mo, d, hh, mi = vals[:5]
                    ss = vals[5] + (vals[6] / 1000
                                    if len(args) == 7 else 0)
                    if any(v != int(v)
                           for v in (y, mo, d, hh, mi)):
                        err(name, "مؤلفه‌ها صحیح‌اند جز ثانیه")
                    # step 1061 (fuzz1057 D1): out-of-range
                    # components normalize into adjacent units
                    # here too, fractional seconds included;
                    # unlike datenum, month < 1 rolls back
                    y, mo, d = int(y), int(mo), int(d)
                    y += (mo - 1) // 12
                    mo = (mo - 1) % 12 + 1
                    row.append(serial_ymd(y, mo, 1) + (d - 1)
                               + (hh * 3600 + mi * 60 + ss)
                               / 86400)
                rows.append(row)
            return make_datetime(rows, fmt, zone,
                                 ncols=shape[1])

        if zone is None and fmt is None and not opts:
            return ORIG[name](it, list(a))
        if len(args) == 1 and isinstance(args[0],
                                         DateTimeArray):
            dt = args[0]
            if fmt is not None:
                dt = make_datetime([list(r) for r in dt.data],
                                   fmt, tz_of(dt),
                                   ncols=dt.shape[1])
            return retime_zone(name, dt, zone) \
                if "timezone" in opts else dt
        if not args:
            if zone is None:
                return ORIG[name](it, list(a))
            now_utc = _dt.datetime.now(_dt.timezone.utc)
            serial = serial_ymd(now_utc.year, now_utc.month,
                                now_utc.day) \
                + (now_utc.hour * 3600 + now_utc.minute * 60
                   + now_utc.second
                   + now_utc.microsecond / 1e6) / 86400
            off, _ = utc_offset(zone, serial)
            return make_datetime([[serial + off / 86400]], fmt,
                                 zone)
        if len(args) == 1 and text_grid(args[0]) is not None:
            shape, texts = text_grid(args[0])
            if shape == (1, 1) and texts[0] is not None \
                    and texts[0].strip().lower() in (
                        "now", "today", "yesterday", "tomorrow") \
                    and zone is not None:
                base = datetime_fn(it, [])
                serial = base.data[0][0]
                if texts[0].strip().lower() != "now":
                    serial = math.floor(serial)
                    if texts[0].strip().lower() == "yesterday":
                        serial -= 1
                    elif texts[0].strip().lower() == "tomorrow":
                        serial += 1
                return make_datetime([[serial]], fmt, zone)
            vals = [np.nan if t is None else
                    parse_text_serial(name, t) for t in texts]
            return make_datetime(rows_of(shape, vals), fmt, zone,
                                 ncols=shape[1])
        # components / datevec matrix with Format and/or zone:
        # build unzoned through the previous builtin, then tag
        plain = list(args)
        if fmt is not None:
            plain += ["Format", fmt]
        dt = ORIG[name](it, plain)
        if not isinstance(dt, DateTimeArray):
            err(name, "ورودی شناخته نشد")
        return make_datetime([list(r) for r in dt.data],
                             dt.fmt, zone, ncols=dt.shape[1])

    # ------------------------------------------- zoned conversions
    def need_dt(name, a, extra=0):
        if len(a) != 1 + extra or not isinstance(
                a[0], DateTimeArray):
            err(name, f"{name}(t)؛ t آرایهٔ datetime است")
        return a[0]

    def posixtime(it, a):
        dt = need_dt("posixtime", a)
        zone = tz_of(dt)
        if zone is None:
            return ORIG["posixtime"](it, a)
        out = []
        for row in dt.data:
            r = []
            for x in row:
                if x != x:
                    r.append(np.nan)
                else:
                    off, _ = wall_offset(zone, x)
                    r.append(round(((x - off / 86400) - 719529)
                                   * 86400, 4))
            out.append(r)
        return np.array(out, dtype=float).reshape(dt.shape) \
            if dt.size else np.empty(dt.shape)

    def juliandate(it, a):
        name = "juliandate"
        if not 1 <= len(a) <= 2 or not isinstance(
                a[0], DateTimeArray):
            err(name, "jd = juliandate(t) یا "
                "juliandate(t,'modifiedjuliandate')")
        kind = "juliandate"
        if len(a) == 2:
            kind = (text_of(a[1]) or "").strip().lower()
            if kind not in ("juliandate", "modifiedjuliandate"):
                err(name, "dateType ‏'juliandate' یا "
                    "'modifiedjuliandate' است")
        dt = a[0]
        zone = tz_of(dt)
        if zone is None and kind == "juliandate":
            return ORIG[name](it, [dt])
        out = []
        for row in dt.data:
            r = []
            for x in row:
                if x != x:
                    r.append(np.nan)
                    continue
                utc = x
                if zone is not None:
                    off, _ = wall_offset(zone, x)
                    utc = x - off / 86400
                r.append(utc + 1721058.5
                         if kind == "juliandate"
                         else utc - 678942)
            out.append(r)
        return np.array(out, dtype=float).reshape(dt.shape) \
            if dt.size else np.empty(dt.shape)

    def isdst(it, a):
        dt = need_dt("isdst", a)
        zone = tz_of(dt)
        if zone is None:
            return ORIG["isdst"](it, a)
        out = [[bool(x == x and wall_offset(zone, x)[1] != 0)
                for x in row] for row in dt.data]
        return np.array(out, dtype=bool).reshape(dt.shape) \
            if dt.size else np.empty(dt.shape, dtype=bool)

    def tzoffset(it, a):
        dt = need_dt("tzoffset", a)
        zone = tz_of(dt)
        if zone is None:
            return ORIG["tzoffset"](it, a)
        offs, dsts = [], []
        for row in dt.data:
            orow, drow = [], []
            for x in row:
                if x != x:
                    orow.append(np.nan)
                    drow.append(np.nan)
                else:
                    off, dst = wall_offset(zone, x)
                    orow.append(off / 86400)
                    drow.append(dst / 86400)
            offs.append(orow)
            dsts.append(drow)
        return multi_out(it, [
            DurationArray(offs, "h", ncols=dt.shape[1]),
            DurationArray(dsts, "h", ncols=dt.shape[1])])

    def convert_to(it, a):
        if len(a) == 2 and isinstance(a[0], DateTimeArray) \
                and tz_of(a[0]) is not None:
            kind = (text_of(a[1]) or "").strip().lower()
            if kind == "posixtime":
                return posixtime(it, [a[0]])
            if kind in ("juliandate", "modifiedjuliandate"):
                return juliandate(it, [a[0], kind])
        return ORIG["convertTo"](it, a)

    # ------------------------------------------------------- D4
    def part_serials(name, v):
        got = serial_grid(name, v)
        if got is None:
            err(name, f"{name} datetime یا سریال یا متن "
                "می‌خواهد")
        return got

    def month_fn(it, a):
        name = "month"
        if not 1 <= len(a) <= 2:
            err(name, "m = month(t) یا month(t,'name')")
        kind = None
        if len(a) == 2:
            kind = (text_of(a[1]) or "").strip().lower()
            if kind not in ("name", "shortname"):
                err(name, "ورودی دوم 'name' یا 'shortname' است")
            if not isinstance(a[0], DateTimeArray):
                err(name, "'name' فقط برای datetime است")
        shape, serials = part_serials(name, a[0])
        if kind:
            vals = ["" if x != x else
                    MONTHS[from_serial(x)[1] - 1]
                    [:3] if kind == "shortname" else
                    MONTHS[from_serial(x)[1] - 1]
                    for x in serials]
            return StringArray(rows_of(shape, vals),
                               ncols=shape[1])
        vals = [np.nan if x != x else float(from_serial(x)[1])
                for x in serials]
        return grid_array(shape, vals)

    def day_fn(it, a):
        name = "day"
        if not 1 <= len(a) <= 2:
            err(name, "d = day(t) یا day(t,dayType)")
        kind = "dayofmonth"
        if len(a) == 2:
            kind = (text_of(a[1]) or "").strip().lower()
            if kind not in ("dayofmonth", "dayofweek",
                            "dayofyear", "name", "shortname"):
                err(name, "dayType یکی از 'dayofmonth' و "
                    "'dayofweek' و 'dayofyear' و 'name' و "
                    "'shortname' است")
            if not isinstance(a[0], DateTimeArray):
                err(name, "dayType فقط برای datetime است")
        shape, serials = part_serials(name, a[0])
        if kind in ("name", "shortname"):
            vals = []
            for x in serials:
                if x != x:
                    vals.append("")
                else:
                    y, mo, d = from_serial(x)[:3]
                    nm = DOWS[civil_weekday(y, mo, d)]
                    vals.append(nm[:3] if kind == "shortname"
                                else nm)
            return StringArray(rows_of(shape, vals),
                               ncols=shape[1])
        vals = []
        for x in serials:
            if x != x:
                vals.append(np.nan)
                continue
            y, mo, d = from_serial(x)[:3]
            if kind == "dayofmonth":
                vals.append(float(d))
            elif kind == "dayofweek":
                vals.append(float(civil_weekday(y, mo, d) + 1))
            else:
                vals.append(float(math.floor(x)
                                  - serial_ymd(y, 1, 1) + 1))
        return grid_array(shape, vals)

    def second_fn(it, a):
        name = "second"
        if not 1 <= len(a) <= 2:
            err(name, "s = second(t) یا second(t,'secondofday')")
        kind = None
        if len(a) == 2:
            kind = (text_of(a[1]) or "").strip().lower()
            if kind != "secondofday":
                err(name, "ورودی دوم 'secondofday' است")
        if not isinstance(a[0], DateTimeArray):
            err(name, "second datetime می‌خواهد")
        dt = a[0]
        vals = []
        for x in dt.flat_column_major():
            if x != x:
                vals.append(np.nan)
                continue
            y, mo, d, hh, mi, ss = from_serial(float(x))
            vals.append(hh * 3600 + mi * 60 + ss
                        if kind else ss)
        return grid_array(dt.shape, vals)

    def weekday_fn(it, a):
        name = "weekday"
        if not 1 <= len(a) <= 3:
            err(name, "[n,name] = weekday(D) یا "
                "weekday(D,'long'|'short')")
        form = "long"          # house default; see docstring
        for extra in a[1:]:
            t = (text_of(extra) or "").strip().lower()
            if t in ("long", "short"):
                form = t
            elif t in ("en_us", "en_gb", "system", "local"):
                pass
            else:
                err(name, "DayForm ‏'long' یا 'short' است")
        shape, serials = part_serials(name, a[0])
        nums, names = [], []
        for x in serials:
            if x != x:
                nums.append(np.nan)
                names.append("")
            else:
                y, mo, d = from_serial(x)[:3]
                wd = civil_weekday(y, mo, d)
                nums.append(float(wd + 1))
                names.append(DOWS[wd] if form == "long"
                             else DOWS[wd][:3])
        return multi_out(it, [
            grid_array(shape, nums),
            StringArray(rows_of(shape, names), ncols=shape[1])])

    # ------------------------------------------- D5 (documented)
    def eomdate(it, a):
        name = "eomdate"
        if len(a) == 1:
            v = a[0]
            if isinstance(v, DateTimeArray):
                rows = []
                for row in v.data:
                    out = []
                    for x in row:
                        if x != x:
                            out.append(np.nan)
                        else:
                            y, mo, _ = from_serial(float(x))[:3]
                            out.append(serial_ymd(
                                y, mo, month_last(y, mo)))
                    rows.append(out)
                return make_datetime(rows, v.fmt, tz_of(v),
                                     ncols=v.shape[1])
            shape, serials = part_serials(name, v)
            vals = []
            for x in serials:
                if x != x:
                    vals.append(np.nan)
                elif not math.isfinite(x):
                    err(name, "Date متناهی است")
                else:
                    y, mo, _ = from_serial(x)[:3]
                    vals.append(serial_ymd(
                        y, mo, month_last(y, mo)))
            return grid_array(shape, vals)
        if len(a) in (2, 3):
            out_type = "datenum"
            if len(a) == 3:
                out_type = (text_of(a[2]) or "").strip().lower()
                if out_type not in ("datenum", "datetime"):
                    err(name, "outputType ‏'datenum' یا "
                        "'datetime' است")
            years = num_grid(name, a[0], "Year")
            months = num_grid(name, a[1], "Month")
            years, months = broadcast(name, [years, months])
            out = np.empty(years.shape, dtype=float)
            for idx in np.ndindex(years.shape):
                y, mo = float(years[idx]), float(months[idx])
                if y != int(y) or y < 0:
                    err(name, "Year عدد صحیح نامنفی است")
                if mo != int(mo) or not 1 <= mo <= 12:
                    err(name, "Month عدد صحیح 1 تا 12 است")
                out[idx] = serial_ymd(int(y), int(mo),
                                      month_last(int(y),
                                                 int(mo)))
            if out_type == "datetime":
                return make_datetime(out.tolist(), None, None,
                                     ncols=out.shape[1])
            return out
        err(name, "DayMonth = eomdate(Date) یا "
            "eomdate(Year,Month,outputType)")

    # ------------------------------------------------------- D6
    _DUR_FORMATS = ("y", "d", "h", "m", "s", "ms", "hh:mm:ss",
                    "hh:mm", "mm:ss", "dd:hh:mm:ss",
                    "dd:hh:mm")

    def duration_fn(it, a):
        name = "duration"
        opts = {}
        args = []
        i = 0
        while i < len(a):
            key = text_of(a[i])
            if key is not None and key.strip().lower() in (
                    "format", "inputformat") and args \
                    and i + 1 < len(a):
                canon = key.strip().lower()
                if canon in opts:
                    err(name, f"گزینهٔ '{key}' دوبار آمده است")
                opts[canon] = a[i + 1]
                i += 2
            else:
                args.append(a[i])
                i += 1
        fmt = None
        if "format" in opts:
            fmt = text_of(opts["format"])
            if fmt is None:
                err(name, "Format رشته است")
            base = re.sub(r"\.S+$", "", fmt.strip())
            if base not in _DUR_FORMATS:
                err(name, "Format یکی از 'y' و 'd' و 'h' و 'm' "
                    "و 's' و 'ms' و 'hh:mm:ss' و 'dd:hh:mm:ss' "
                    "و 'mm:ss' و 'hh:mm' است (با .SSS اختیاری)")
            fmt = fmt.strip()
        if "inputformat" in opts:
            ifmt = text_of(opts["inputformat"])
            if ifmt is None or len(args) != 1 \
                    or text_grid(args[0]) is None:
                err(name, "InputFormat با متن می‌آید: "
                    "duration('01:30:00','InputFormat',"
                    "'hh:mm:ss')")
            shape, texts = text_grid(args[0])
            vals = [np.nan if t is None else
                    parse_duration_text(name, t, ifmt)
                    for t in texts]
            dur = DurationArray(rows_of(shape, vals), "h",
                                ncols=shape[1])
        elif len(args) == 1 and text_of(args[0]) is None \
                and not isinstance(args[0], DurationArray) \
                and text_grid(args[0]) is None:
            g = num_grid(name, args[0], "X")
            if g.shape[1] == 3 and g.size > 1:
                rows = [[(r[0] * 3600 + r[1] * 60 + r[2])
                         / 86400] for r in g]
                dur = DurationArray(rows, "h")
            else:
                dur = ORIG[name](it, args)
        else:
            dur = ORIG[name](it, args)
        if fmt is not None:
            unit = {"y": "y", "d": "d", "h": "h", "m": "m",
                    "s": "s", "ms": "ms"}.get(
                        re.sub(r"\.S+$", "", fmt), "h")
            out = FormattedDuration(
                [list(r) for r in dur.data], unit,
                ncols=dur.shape[1])
            out.fmt = fmt
            return out
        return dur

    def parse_duration_text(name, text, fmt):
        tokens = ("dd", "hh", "mm", "ss", "SSS")
        rx = {"dd": r"(\d+)", "hh": r"(\d+)", "mm": r"(\d{1,2})",
              "ss": r"(\d{1,2})", "SSS": r"(\d{1,9})"}
        pat, fields, i = [], [], 0
        while i < len(fmt):
            for tok in tokens:
                if fmt.startswith(tok, i):
                    pat.append(rx[tok])
                    fields.append(tok)
                    i += len(tok)
                    break
            else:
                pat.append(re.escape(fmt[i]))
                i += 1
        t = text.strip()
        sign = -1 if t.startswith("-") else 1
        m = re.fullmatch("".join(pat), t.lstrip("+-"))
        if not m:
            err(name, f"مدت {text!r} با InputFormat {fmt!r} "
                "نمی‌خواند")
        got = dict(zip(fields, m.groups()))
        secs = int(got.get("dd", 0)) * 86400 \
            + int(got.get("hh", 0)) * 3600 \
            + int(got.get("mm", 0)) * 60 \
            + float(got.get("ss", 0))
        if "SSS" in got:
            secs += float("0." + got["SSS"])
        return sign * secs / 86400

    _CAL_UNITS = ("years", "quarters", "months", "weeks",
                  "days", "time")

    def split_fn(it, a):
        name = "split"
        if a and isinstance(a[0], CalDur):
            if len(a) > 2:
                err(name, "[y,m,d,t] = split(calDur,units)")
            units = ["years", "months", "days", "time"]
            if len(a) == 2:
                items = text_grid(a[1])
                if items is None:
                    err(name, "units نام واحدهای تقویمی است")
                units = []
                for t in items[1]:
                    key = (t or "").strip().lower()
                    if key not in _CAL_UNITS:
                        err(name, "units یکی از 'years' و "
                            "'quarters' و 'months' و 'weeks' و "
                            "'days' و 'time' است")
                    units.append(key)
                order = [_CAL_UNITS.index(u) for u in units]
                if order != sorted(order) \
                        or len(set(order)) != len(order):
                    err(name, "units به ترتیب نزولی باشد")
            if it._nout_stack[-1] > len(units):
                err(name, f"split برای {len(units)} واحد، "
                    f"{len(units)} خروجی دارد")
            cal = a[0]
            cols = {u: [] for u in units}
            for months, days, secs in cal.flat_column_major():
                rem_m, rem_d = months, days
                vals = {}
                for u in units:
                    if u == "years":
                        vals[u] = math.trunc(rem_m / 12)
                        rem_m -= vals[u] * 12
                    elif u == "quarters":
                        vals[u] = math.trunc(rem_m / 3)
                        rem_m -= vals[u] * 3
                    elif u == "months":
                        vals[u] = rem_m
                        rem_m = 0
                    elif u == "weeks":
                        vals[u] = math.trunc(rem_d / 7)
                        rem_d -= vals[u] * 7
                    elif u == "days":
                        vals[u] = rem_d
                        rem_d = 0
                    else:
                        vals[u] = secs / 86400
                for u in units:
                    cols[u].append(float(vals[u]))
            outs = []
            for u in units:
                if u == "time":
                    outs.append(DurationArray(
                        rows_of(cal.shape, cols[u]), "h",
                        ncols=cal.shape[1]))
                else:
                    outs.append(grid_array(cal.shape, cols[u]))
            return multi_out(it, outs)
        if a and isinstance(a[0], DurationArray):
            err(name, "split فقط calendarDuration را می‌شکافد؛ "
                "برای duration از hms استفاده کن")
        if it._nout_stack[-1] > 2 and a \
                and text_grid(a[0]) is not None:
            err(name, "split رشته‌ای دو خروجی دارد")
        return ORIG[name](it, a)

    # ------------------------------------------------------- D7
    def dateshift(it, a):
        name = "dateshift"
        if len(a) >= 3 and (text_of(a[1]) or "") \
                .strip().lower() == "dayofweek":
            if len(a) > 4 or not isinstance(a[0],
                                            DateTimeArray):
                err(name, "t2 = dateshift(t,'dayofweek',dow"
                    "[,rule])")
            dt = a[0]
            dow_text = text_of(a[2])
            targets = None
            if dow_text is not None:
                key = dow_text.strip().lower()
                aliases = {
                    "sunday": 1, "sun": 1, "monday": 2, "mon": 2,
                    "tuesday": 3, "tue": 3, "tues": 3,
                    "wednesday": 4, "wed": 4, "thursday": 5,
                    "thu": 5, "thur": 5, "thurs": 5,
                    "friday": 6, "fri": 6, "saturday": 7,
                    "sat": 7}
                if key in aliases:
                    targets = {aliases[key]}
                elif key == "weekend":
                    targets = {1, 7}
                elif key == "weekday":
                    targets = {2, 3, 4, 5, 6}
                else:
                    err(name, "dow نام روز یا عدد 1 تا 7 یا "
                        "'weekend' یا 'weekday' است")
            else:
                g = num_grid(name, a[2], "dow")
                if g.size != 1 or float(g.ravel()[0]) \
                        != int(float(g.ravel()[0])) \
                        or not 1 <= int(float(g.ravel()[0])) <= 7:
                    err(name, "dow عدد صحیح 1 تا 7 است "
                        "(1=Sunday)")
                targets = {int(float(g.ravel()[0]))}
            rule = "next"
            numeric_rule = None
            if len(a) == 4:
                rt = text_of(a[3])
                if rt is not None:
                    rule = rt.strip().lower()
                    if rule == "prev":
                        rule = "previous"
                    if rule not in ("next", "previous",
                                    "nearest"):
                        err(name, "rule عدد صحیح یا 'next' یا "
                            "'previous' یا 'nearest' است")
                else:
                    if len(targets) > 1:
                        err(name, "rule عددی با 'weekend' و "
                            "'weekday' نمی‌آید")
                    numeric_rule = num_grid(name, a[3], "rule")
                    if not np.all(np.isfinite(numeric_rule)) \
                            or not np.all(
                                numeric_rule
                                == np.round(numeric_rule)):
                        err(name, "rule عدد صحیح است")
            if numeric_rule is not None:
                shape = broadcast(
                    name, [np.empty(dt.shape),
                           numeric_rule])[0].shape
                rules = np.broadcast_to(numeric_rule, shape)
            else:
                shape = dt.shape
                rules = None
            rows = []
            for i in range(shape[0]):
                row = []
                for j in range(shape[1]):
                    x = float(dt.data[min(i, dt.shape[0] - 1)]
                              [min(j, dt.shape[1] - 1)]) \
                        if dt.size else np.nan
                    if x != x:
                        row.append(np.nan)
                        continue
                    base = math.floor(x)
                    # step 1061 (fuzz1057 D4): the time of day
                    # is preserved, not dropped to midnight
                    frac = x - base
                    y, mo, d = from_serial(base)[:3]
                    cur = civil_weekday(y, mo, d) + 1
                    if rules is not None:
                        back = (cur - next(iter(targets))) % 7
                        row.append(float(
                            base - back
                            + 7 * int(rules[i, j])) + frac)
                    elif rule == "next":
                        delta = min((t - cur) % 7
                                    for t in targets)
                        row.append(float(base + delta) + frac)
                    elif rule == "previous":
                        delta = min((cur - t) % 7
                                     for t in targets)
                        row.append(float(base - delta) + frac)
                    else:
                        fwd = min((t - cur) % 7 for t in targets)
                        back = min((cur - t) % 7
                                   for t in targets)
                        row.append(float(base + fwd
                                         if fwd <= back
                                         else base - back)
                                   + frac)
                rows.append(row)
            return make_datetime(rows, dt.fmt, tz_of(dt),
                                 ncols=shape[1])
        return ORIG[name](it, a)

    # -------------------------------------------------- register
    def entry(name, fn, help_text, arity=None):
        return (fn, help_text,
                arity if arity is not None
                else ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, CAT))

    return {
        "datenum": entry(
            "datenum", datenum,
            "n = datenum(Y,M,D[,H,MN,S]) یا datenum(DateVector)"
            " یا datenum(DateString[,formatIn,PivotYear]) یا "
            "datenum(t)\n"
            "شمارهٔ سریالی تاریخ: مؤلفه‌ها آرایهٔ هم‌اندازه یا "
            "اسکالر پخش‌شونده‌اند، DateVector ماتریس m در 3 یا "
            "m در 6 و خروجی ستونی است، و مقدار بیرون از بازه "
            "سرریز می‌شود (ماه کمتر از 1، یک گرفته می‌شود؛ فقط "
            "ثانیه کسری می‌شود).\n"
            "مثال: n = datenum(2000,1,1)",
            arity=(-6, 1)),
        "datevec": entry(
            "datevec", datevec,
            "v = datevec(DateNumber) یا [Y,M,D,H,MN,S] = "
            "datevec(DateNumber)\n"
            "بردارهای تاریخ m در 6 برای هر سریال (بردار ورودی "
            "ستونی خوانده می‌شود؛ ثانیه کسری می‌ماند)؛ متن با "
            "قالب اختیاری نیز پذیرفته است.\n"
            "مثال: v = datevec([738917; 739282])",
            arity=(-3, 6)),
        "datestr": entry(
            "datestr", datestr,
            "s = datestr(D[,formatOut,PivotYear])\n"
            "متن تاریخ از سریال یا datetime یا DateVector؛ "
            "formatOut رشتهٔ نشانه‌ها یا شمارهٔ قالب -1 تا 31 "
            "است (14 و 16 ساعت 12ساعته با AM/PM و بی صفر "
            "پیشرو، 23 صورت mm/dd/yyyy و 30 و 31 صورت‌های "
            "ISO است).\n"
            "مثال: s = datestr(datenum(2023,1,31), 23)",
            arity=(-3, 1)),
        "datetime": entry(
            "datetime", datetime_fn,
            "t = datetime(Y,M,D[,H,MI,S]) یا datetime(text"
            "[,'InputFormat',fmt]) یا datetime(X,'ConvertFrom'"
            ",kind) با 'TimeZone' و 'Format' اختیاری\n"
            "ConvertFrom یکی از 'datenum' و 'posixtime' و "
            "'excel' و 'excel1904' و 'juliandate' و "
            "'modifiedjuliandate' و 'yyyymmdd' است؛ TimeZone "
            "نام IANA یا 'UTC' یا آفست '+03:30' است و "
            "posixtime و isdst و tzoffset آن را به کار "
            "می‌گیرند. ثانیه کسری می‌ماند.\n"
            "مثال: t = datetime(0,'ConvertFrom','posixtime')",
            arity=(-1, 1)),
        "duration": entry(
            "duration", duration_fn,
            "d = duration(H,M,S[,'Format',fmt]) یا "
            "duration(text,'InputFormat',fmt)\n"
            "طول ثابت زمان؛ Format یکی از 'y' و 'd' و 'h' و "
            "'m' و 's' و 'ms' و 'hh:mm:ss' و 'dd:hh:mm:ss' و "
            "'mm:ss' است.\n"
            "مثال: d = duration(1,30,0,'Format','hh:mm:ss')",
            arity=(-1, 1)),
        "month": entry(
            "month", month_fn,
            "m = month(t) یا month(t,'name'|'shortname')\n"
            "شماره یا نام ماه datetime (سریال و متن فقط شماره "
            "می‌دهند).\n"
            "مثال: m = month(datetime(2023,1,31),'name')",
            arity=(-2, 1)),
        "day": entry(
            "day", day_fn,
            "d = day(t[,dayType])\n"
            "dayType یکی از 'dayofmonth' (پیش‌فرض) و "
            "'dayofweek' و 'dayofyear' و 'name' و 'shortname' "
            "است.\n"
            "مثال: d = day(datetime(2023,1,31),'name')",
            arity=(-2, 1)),
        "second": entry(
            "second", second_fn,
            "s = second(t) یا second(t,'secondofday')\n"
            "ثانیهٔ datetime با بخش کسری، یا ثانیه‌های سپری‌شده "
            "از نیمه‌شب.\n"
            "مثال: s = second(datetime(2023,1,1,0,0,1.5))",
            arity=(-2, 1)),
        "weekday": entry(
            "weekday", weekday_fn,
            "[n,name] = weekday(D[,'long'|'short'])\n"
            "روز هفته (1=Sunday تا 7=Saturday) برای datetime "
            "یا سریال یا متن؛ خروجی دوم نام روز است.\n"
            "مثال: n = weekday(datenum(2023,1,1))",
            arity=(-3, 2)),
        "eomdate": entry(
            "eomdate", eomdate,
            "d = eomdate(Date) یا eomdate(Year,Month"
            "[,outputType])\n"
            "سریال (یا با outputType ‏'datetime' مقدار "
            "datetime) واپسین روز ماه؛ Date سریال یا متن یا "
            "datetime است و Year و Month آرایهٔ پخش‌شونده‌اند.\n"
            "مثال: d = eomdate(2001, 2)", arity=(-3, 1)),
        "split": entry(
            "split", split_fn,
            "[y,m,d,t] = split(calDur[,units]) یا "
            "split(str[,delim[,dim]])\n"
            "calendarDuration به واحدهای نزولی 'years' و "
            "'quarters' و 'months' و 'weeks' و 'days' و "
            "'time' شکافته می‌شود (پیش‌فرض سال و ماه و روز و "
            "زمان)؛ صورت رشته‌ای همان split متن است و "
            "duration با hms شکافته می‌شود.\n"
            "مثال: [y,m,d] = split(calendarDuration(1,2,3),"
            "{'years','months','days'})", arity=(-3, -1)),
        "dateshift": entry(
            "dateshift", dateshift,
            HELP.get("dateshift", "dateshift")
            + "\n'dayofweek' با rule متنی 'next' (همان روز یا "
            "پس از آن) و 'previous' (همان روز یا پیش از آن) و "
            "'nearest' و dow نام روز یا 'weekend' یا 'weekday' "
            "نیز هست؛ بی rule پیش‌فرض 'next' و نتیجه "
            "نیمه‌شب است.",
            arity=(-4, 1)),
        "posixtime": entry(
            "posixtime", posixtime,
            HELP.get("posixtime", "posixtime")
            + "\ndatetime دارای TimeZone با آفست همان منطقه "
            "به UTC برگردانده می‌شود.", arity=(1, 1)),
        "juliandate": entry(
            "juliandate", juliandate,
            HELP.get("juliandate", "juliandate")
            + "\njd = juliandate(t,'modifiedjuliandate') تاریخ "
            "ژولیانی اصلاح‌شده (از نیمه‌شب 17-Nov-1858 UTC) "
            "است و TimeZone لحاظ می‌شود.", arity=(-2, 1)),
        "isdst": entry(
            "isdst", isdst,
            HELP.get("isdst", "isdst")
            + "\ndatetime دارای TimeZone در ساعت تابستانی "
            "همان منطقه سنجیده می‌شود.", arity=(1, 1)),
        "tzoffset": entry(
            "tzoffset", tzoffset,
            HELP.get("tzoffset", "tzoffset")
            + "\ndatetime دارای TimeZone آفست و جابه‌جایی "
            "ساعت تابستانی واقعی می‌دهد.", arity=(1, 2)),
        "convertTo": entry(
            "convertTo", convert_to,
            HELP.get("convertTo", "convertTo")
            + "\nبرای datetime دارای TimeZone صورت‌های "
            "'posixtime' و 'juliandate' و 'modifiedjuliandate' "
            "با آفست منطقه حساب می‌شوند.", arity=(-2, 1)),
    }
